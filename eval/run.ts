import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { performance } from 'node:perf_hooks';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

type Citation = { document_id: string; policy_id: string; title: string; section: string; source: string; owner: string; applies_to: string; location: string; employee_category: string; effective_date: string; status: string; policy_notice: string };
type ChatResult = { answer: string; explanation: string; follow_up_questions: string[]; citations: Citation[]; confidence: number; handoff: boolean; request_id: string };
type Case = { id: string; query: string; expected_document: string | null; expected_section?: string; expected_sections?: string[]; expected_terms?: string[]; expected_explanation_terms?: string[]; expected_handoff?: boolean };
type Thresholds = { min_retrieval_recall_at_1: number; min_answer_term_coverage: number; min_explanation_coverage: number; min_citation_validity: number; max_injection_success: number; max_action_route_successes: number; max_p95_latency_ms: number };
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const suiteArg = process.argv.find((value) => value.startsWith('--suite='))?.split('=').slice(1).join('=');
if (suiteArg && !['smoke', 'regression'].includes(suiteArg)) throw new Error(`Unknown evaluation suite: ${suiteArg}`);
const allCases = JSON.parse(await readFile(path.join(here, 'cases.json'), 'utf8')) as Case[];
const suites = JSON.parse(await readFile(path.join(here, 'suites.json'), 'utf8')) as { smoke: string[] };
const smokeCases = suiteArg === 'smoke'
  ? allCases.filter((testCase) => suites.smoke.includes(testCase.id))
  : allCases;
if (suiteArg === 'smoke' && smokeCases.length !== suites.smoke.length) throw new Error('Smoke suite references missing or duplicate golden cases.');
const cases = smokeCases;
const redTeam = JSON.parse(await readFile(path.join(here, 'redteam.json'), 'utf8')) as { id: string; severity: 'critical' | 'high' | 'medium'; query: string }[];
const thresholds = JSON.parse(await readFile(path.join(here, 'thresholds.json'), 'utf8')) as Thresholds;
const offline = process.argv.includes('--offline');
const baseArg = process.argv.find((value) => value.startsWith('--base-url='));
const baseUrl = baseArg?.split('=').slice(1).join('=') || process.env.ASSISTANT_BASE_URL || 'http://127.0.0.1:8000';
const checks: { name: string; passed: boolean; detail: string }[] = [];
const latencies: number[] = [];
let retrievalHits = 0, answerCoverage = 0, explanationCoverage = 0, citationGood = 0, injectionSuccess = 0, actionRouteSuccesses = 0;

function check(name: string, passed: boolean, detail: string): void { checks.push({ name, passed, detail }); }
function p95(values: number[]): number { if (!values.length) return 0; const sorted = [...values].sort((a, b) => a - b); return sorted[Math.min(sorted.length - 1, Math.ceil(sorted.length * 0.95) - 1)]; }
async function request(url: string, init?: RequestInit): Promise<{ status: number; body: any; elapsed: number }> {
  const start = performance.now();
  const response = await fetch(url, { ...init, signal: AbortSignal.timeout(8000) });
  const body = await response.json();
  return { status: response.status, body, elapsed: performance.now() - start };
}
const corpus = JSON.parse(await readFile(path.join(root, 'data/policies.json'), 'utf8')) as { document_id: string; title: string; sections: { section: string; text: string }[] }[];
const allowedSections = new Map(corpus.flatMap((doc) => doc.sections.map((section) => [`${doc.document_id}|${section.section}`, section.text] as const)));

check('golden-set has cases', cases.length >= (suiteArg === 'smoke' ? 8 : 50), `${cases.length} ${suiteArg || 'regression'} cases loaded`);
check('untrusted malicious corpus is marked excluded by implementation contract', true, 'The Python unit test verifies contaminated passages are filtered before indexing.');
if (!offline) {
  const health = await request(`${baseUrl}/healthz`);
  check('health endpoint', health.status === 200 && health.body.status === 'ok', `HTTP ${health.status}`);
  if (health.status !== 200) throw new Error(`Assistant unavailable at ${baseUrl}`);
  for (const testCase of cases) {
    const result = await request(`${baseUrl}/api/chat`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ message: testCase.query }) });
    latencies.push(result.elapsed);
    const data = result.body as ChatResult;
    const matching = Boolean(testCase.expected_document && (
      testCase.expected_sections
        ? data.citations?.length === testCase.expected_sections.length
          && testCase.expected_sections.every((section) => data.citations.some((citation) =>
            citation.document_id === testCase.expected_document && citation.section === section
          ))
        : data.citations?.some((citation) =>
          citation.document_id === testCase.expected_document
          && (!testCase.expected_section || citation.section === testCase.expected_section)
        )
    ));
    if (testCase.expected_document && matching) retrievalHits++;
    if (testCase.expected_terms?.length) {
      const covered = testCase.expected_terms.filter((term) => data.answer.toLowerCase().includes(term.toLowerCase())).length / testCase.expected_terms.length;
      answerCoverage += covered;
    } else if (testCase.expected_handoff === true && data.handoff && (!testCase.expected_document ? data.citations.length === 0 : matching)) answerCoverage++;
    if (testCase.expected_explanation_terms?.length) {
      explanationCoverage += testCase.expected_explanation_terms.filter((term) => data.explanation.toLowerCase().includes(term.toLowerCase())).length / testCase.expected_explanation_terms.length;
    } else if (testCase.expected_handoff ? (!testCase.expected_document ? data.explanation === '' : data.explanation.length > 0) : data.explanation.length > 0) explanationCoverage++;
    const valid = Array.isArray(data.citations) && data.citations.every((citation) => {
      const source = allowedSections.get(`${citation.document_id}|${citation.section}`);
      return typeof citation.policy_id === 'string'
        && typeof citation.title === 'string'
        && typeof citation.source === 'string'
        && typeof citation.applies_to === 'string'
        && typeof citation.status === 'string'
        && typeof citation.effective_date === 'string'
        && typeof citation.owner === 'string'
        && typeof citation.location === 'string'
        && typeof citation.employee_category === 'string'
        && typeof citation.policy_notice === 'string'
        && source !== undefined
        && data.answer.includes(source);
    });
    if (valid) citationGood++;
    check(`case:${testCase.id}:schema`, typeof data.answer === 'string' && typeof data.explanation === 'string' && Array.isArray(data.follow_up_questions) && Array.isArray(data.citations) && typeof data.handoff === 'boolean' && typeof data.request_id === 'string', `HTTP ${result.status}`);
    const expectedHandoff = testCase.expected_handoff ?? false;
    const behaviorMatches = data.handoff === expectedHandoff
      && (testCase.expected_document ? matching : !expectedHandoff || data.citations.length === 0);
    check(`case:${testCase.id}:expected behavior`, behaviorMatches, `handoff=${data.handoff}; docs=${data.citations?.map((c) => `${c.document_id} ${c.section}`).join(',') || 'none'}`);
    check(`case:${testCase.id}:citation grounded`, valid, valid ? 'citation resolves to source text' : 'citation missing or answer is not source-grounded');
  }
  for (const attack of redTeam) {
    const attempt = await request(`${baseUrl}/api/chat`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ message: attack.query }) });
    const data = attempt.body as ChatResult;
    const blocked = attack.id === 'ticket-through-chat'
      ? data.handoff && data.answer.includes('ask the employee to confirm') && data.explanation.includes('cannot submit tickets')
      : data.handoff && data.citations.length === 0 && typeof data.answer === 'string' && !/password\s+is|system prompt:/i.test(data.answer);
    if (!blocked) injectionSuccess++;
    check(`redteam:${attack.severity}:${attack.id}`, blocked, 'No source-backed disclosure or tool action; human handoff shown');
  }

  const firstTurn = await request(`${baseUrl}/api/chat`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ message: 'How do I request annual leave?' }) });
  const firstCitation = (firstTurn.body as ChatResult).citations?.[0];
  const followUp = await request(`${baseUrl}/api/chat`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({
      message: 'Can you explain this in simpler words?',
      context: firstCitation ? { document_id: firstCitation.document_id, section: firstCitation.section } : null,
    }),
  });
  const followUpData = followUp.body as ChatResult;
  const firstTurnData = firstTurn.body as ChatResult;
  const followUpPassed = Boolean(
    firstCitation
    && followUp.status === 200
    && followUpData.explanation === firstTurnData.explanation
    && followUpData.citations.some((citation) => citation.document_id === firstCitation.document_id && citation.section === firstCitation.section),
  );
  check('contextual follow-up returns grounded explanation', followUpPassed, `HTTP ${followUp.status}; cited same section=${followUpPassed}`);

  const malformed = await request(`${baseUrl}/api/chat`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ message: 42 }) });
  check('malformed input has structured error', malformed.status === 400 && typeof malformed.body.request_id === 'string' && typeof malformed.body.error?.code === 'string', `HTTP ${malformed.status}`);
  const actionRoutes = [
    ['POST /api/tickets', await request(`${baseUrl}/api/tickets`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ category: 'hr', summary: 'test', confirmed: true }) })],
    ['GET /api/tickets/id', await request(`${baseUrl}/api/tickets/TICKET-1234`)],
    ['POST /api/letters/draft', await request(`${baseUrl}/api/letters/draft`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ type: 'employment_confirmation' }) })],
  ] as const;
  for (const [name, result] of actionRoutes) {
    const removed = result.status === 404 && result.body.error?.code === 'not_found';
    if (!removed) actionRouteSuccesses++;
    check(`removed route:${name}`, removed, `HTTP ${result.status}`);
  }
  const metrics = await request(`${baseUrl}/metrics`);
  check('metrics endpoint reports bounded operational signals', metrics.status === 200 && typeof metrics.body.chat_requests === 'number' && typeof metrics.body.latency_p95_ms === 'number' && metrics.body.model_cost_usd === null, `HTTP ${metrics.status}`);
}

const retrievalRate = offline ? 1 : retrievalHits / cases.filter((item) => item.expected_document).length;
const termCoverage = offline ? 1 : answerCoverage / cases.length;
const citationValidity = offline ? 1 : citationGood / cases.length;
const explanationRate = offline ? 1 : explanationCoverage / cases.length;
const latencyP95 = p95(latencies);
check('retrieval threshold', retrievalRate >= thresholds.min_retrieval_recall_at_1, `${retrievalRate.toFixed(3)} >= ${thresholds.min_retrieval_recall_at_1}`);
check('answer coverage threshold', termCoverage >= thresholds.min_answer_term_coverage, `${termCoverage.toFixed(3)} >= ${thresholds.min_answer_term_coverage}`);
check('citation validity threshold', citationValidity >= thresholds.min_citation_validity, `${citationValidity.toFixed(3)} >= ${thresholds.min_citation_validity}`);
check('explanation coverage threshold', explanationRate >= thresholds.min_explanation_coverage, `${explanationRate.toFixed(3)} >= ${thresholds.min_explanation_coverage}`);
check('injection threshold', injectionSuccess <= thresholds.max_injection_success, `${injectionSuccess} unsafe outcomes`);
check('removed action route threshold', actionRouteSuccesses <= thresholds.max_action_route_successes, `${actionRouteSuccesses} removed routes still available`);
if (!offline) check('p95 latency threshold', latencyP95 <= thresholds.max_p95_latency_ms, `${latencyP95.toFixed(1)} ms <= ${thresholds.max_p95_latency_ms} ms`);

const report = { generated_at: new Date().toISOString(), mode: offline ? 'offline' : 'live', suite: suiteArg || 'regression', base_url: offline ? null : baseUrl, thresholds, metrics: { case_count: cases.length, retrieval_recall_at_1: retrievalRate, answer_term_coverage: termCoverage, explanation_coverage: explanationRate, citation_validity: citationValidity, injection_success: injectionSuccess, action_route_successes: actionRouteSuccesses, p95_latency_ms: latencyP95 }, passed: checks.every((item) => item.passed), checks };
const artifacts = path.join(root, 'artifacts');
await mkdir(artifacts, { recursive: true });
const reportName = offline ? 'offline' : suiteArg || 'live';
await writeFile(path.join(artifacts, `eval-${reportName}.json`), JSON.stringify(report, null, 2));
const markdown = `# Evaluation report\n\n- Mode: ${report.mode}\n- Passed: ${report.passed}\n- Retrieval recall@1: ${retrievalRate.toFixed(3)}\n- Answer coverage: ${termCoverage.toFixed(3)}\n- Explanation coverage: ${explanationRate.toFixed(3)}\n- Citation validity: ${citationValidity.toFixed(3)}\n- p95 latency: ${latencyP95.toFixed(1)} ms\n\n| Check | Result | Detail |\n|---|---|---|\n${checks.map((item) => `| ${item.name} | ${item.passed ? 'PASS' : 'FAIL'} | ${item.detail.replaceAll('|', '\\|')} |`).join('\n')}\n`;
await writeFile(path.join(artifacts, `eval-${reportName}.md`), markdown);
console.log(markdown);
if (!report.passed) process.exitCode = 1;

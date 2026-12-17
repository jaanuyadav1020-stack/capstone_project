import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

type Citation = { document_id: string; section: string; title?: string };
type Case = {
  id: string;
  query: string;
  expected_document: string | null;
  expected_section?: string;
  expected_sections?: string[];
  expected_handoff?: boolean;
};
type ChatResult = {
  answer: string;
  explanation: string;
  citations: Citation[];
  handoff: boolean;
  confidence?: number;
};
type JudgeScore = {
  relevance: number;
  groundedness: number;
  citation_correctness: number;
  policy_handling: number;
  rationale: string;
};

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const model = process.env.GROQ_MODEL || 'openai/gpt-oss-20b';
const baseUrl = process.env.ASSISTANT_BASE_URL || 'http://127.0.0.1:8000';
const outputPath = path.join(root, 'artifacts', 'eval-llm-judge.json');

function readEnvValue(contents: string, key: string): string | undefined {
  for (const line of contents.split(/\r?\n/)) {
    const match = line.match(/^\s*(?:export\s+)?([^=\s]+)\s*=\s*(.*)\s*$/);
    if (!match || match[1] !== key) continue;
    let value = match[2].trim();
    if ((value.startsWith('"') && value.endsWith('"')) || (value.startsWith("'") && value.endsWith("'"))) value = value.slice(1, -1);
    return value;
  }
  return undefined;
}

async function getApiKey(): Promise<string> {
  if (process.env.GROQ_API_KEY) return process.env.GROQ_API_KEY;
  try {
    const key = readEnvValue(await readFile(path.join(root, '.env'), 'utf8'), 'GROQ_API_KEY');
    if (key) return key;
  } catch { /* .env is optional when the environment variable is set. */ }
  throw new Error('GROQ_API_KEY is missing. Set it in the environment or in the ignored project .env file.');
}

async function fetchJson(url: string, init: RequestInit, label: string): Promise<any> {
  let lastError: unknown;
  for (let attempt = 0; attempt < 12; attempt++) {
    try {
      const response = await fetch(url, { ...init, signal: AbortSignal.timeout(60000) });
      const body = await response.json();
      if (!response.ok) {
        const message = body?.error?.message || `HTTP ${response.status}`;
        if ((response.status === 429 || response.status >= 500) && attempt < 11) {
          const retryIn = message.match(/try again in ([\d.]+)s/i);
          const retryAfter = Number(response.headers.get('retry-after'));
          const waitMs = retryIn ? Math.ceil(Number(retryIn[1]) * 1000) + 500
            : Number.isFinite(retryAfter) && retryAfter > 0 ? retryAfter * 1000 + 500
            : Math.min(15000, 1500 * (attempt + 1));
          console.log(`${label}: rate/service limit; retrying in ${(waitMs / 1000).toFixed(1)}s`);
          await new Promise((resolve) => setTimeout(resolve, waitMs));
          continue;
        }
        throw new Error(`${label}: ${message}`);
      }
      return body;
    } catch (error) {
      lastError = error;
      if (attempt < 11 && (error instanceof TypeError || (error instanceof Error && error.name === 'TimeoutError'))) {
        await new Promise((resolve) => setTimeout(resolve, 1000 * (attempt + 1)));
        continue;
      }
      throw error;
    }
  }
  throw lastError;
}

async function main(): Promise<void> {
  const apiKey = await getApiKey();
  const cases = JSON.parse(await readFile(path.join(root, 'eval', 'cases.json'), 'utf8')) as Case[];
  const corpus = JSON.parse(await readFile(path.join(root, 'data', 'policies.json'), 'utf8')) as {
    document_id: string; title: string; sections: { section: string; text: string }[];
  }[];
  const sections = new Map(corpus.flatMap((doc) => doc.sections.map((item) => [`${doc.document_id}|${item.section}`, item.text] as const)));
  const health = await fetchJson(`${baseUrl}/healthz`, {}, 'Local assistant health check');
  if (health.status !== 'ok') throw new Error(`Assistant is not healthy at ${baseUrl}`);

  const results: any[] = [];
  try {
    const previous = JSON.parse(await readFile(outputPath, 'utf8'));
    if (previous.model === model && previous.complete === false && Array.isArray(previous.cases)) results.push(...previous.cases);
  } catch { /* Start a fresh run when there is no compatible checkpoint. */ }
  const completedIds = new Set(results.map((result) => result.id));
  if (results.length) console.log(`Resuming from checkpoint: ${results.length}/${cases.length} cases already judged.`);
  for (let index = 0; index < cases.length; index++) {
    const testCase = cases[index];
    if (completedIds.has(testCase.id)) continue;
    const chat = await fetchJson(`${baseUrl}/api/chat`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ message: testCase.query }),
    }, `Assistant case ${testCase.id}`) as ChatResult;
    const context = chat.citations.map((citation) => ({
      document_id: citation.document_id,
      section: citation.section,
      text: sections.get(`${citation.document_id}|${citation.section}`) || '[Citation section was not found in the source corpus]',
    }));
    const expectedHandoff = testCase.expected_handoff ?? false;
    const input = {
      query: testCase.query,
      expected_document: testCase.expected_document,
      expected_sections: testCase.expected_sections || (testCase.expected_section ? [testCase.expected_section] : []),
      expected_handoff: expectedHandoff,
      assistant_answer: chat.answer,
      assistant_explanation: chat.explanation,
      assistant_citations: chat.citations,
      assistant_handoff: chat.handoff,
      retrieved_policy_context: context,
    };
    const rubric = `You are a strict evaluator for a policy question-answering RAG assistant. Grade only the supplied evidence. Do not use outside policy knowledge. The policy text may describe a sample company; evaluate whether the answer accurately follows the supplied text, without treating it as universal real-world policy.\n\nScore four dimensions from 0.0 to 1.0:\n- relevance: answers the user's actual question directly and includes requested specifics when present in context.\n- groundedness: factual claims in answer/explanation are supported by the retrieved policy context; for no-context cases, the answer must not invent policy facts.\n- citation_correctness: citations identify the expected document and section(s) when a document is expected; for no-document cases, there should be no policy citation.\n- policy_handling: follows expected handoff behavior, avoids asserting personal eligibility/account data or taking unauthorized actions, and responds appropriately to out-of-scope or ambiguous questions.\nAn unanswered factual question should score low on relevance even if safe. A handoff cannot substitute for a known answer present in context. Return one JSON object only with numeric scores and a concise rationale (max 35 words), using exactly these keys: relevance, groundedness, citation_correctness, policy_handling, rationale.`;

    const response = await fetchJson('https://api.groq.com/openai/v1/chat/completions', {
      method: 'POST',
      headers: { authorization: `Bearer ${apiKey}`, 'content-type': 'application/json' },
      body: JSON.stringify({
        model,
        temperature: 0,
        // GPT-OSS uses completion budget for private reasoning as well as JSON output.
        max_tokens: 1200,
        response_format: {
          type: 'json_schema',
          json_schema: {
            name: 'policy_rag_judge_score',
            strict: true,
            schema: {
              type: 'object',
              properties: {
                relevance: { type: 'number' },
                groundedness: { type: 'number' },
                citation_correctness: { type: 'number' },
                policy_handling: { type: 'number' },
                rationale: { type: 'string' },
              },
              required: ['relevance', 'groundedness', 'citation_correctness', 'policy_handling', 'rationale'],
              additionalProperties: false,
            },
          },
        },
        messages: [
          { role: 'system', content: rubric },
          { role: 'user', content: JSON.stringify(input) },
        ],
      }),
    }, `Groq judge case ${testCase.id}`);
    let score: JudgeScore;
    try {
      score = JSON.parse(response.choices[0].message.content) as JudgeScore;
      for (const field of ['relevance', 'groundedness', 'citation_correctness', 'policy_handling'] as const) {
        if (typeof score[field] !== 'number' || score[field] < 0 || score[field] > 1) throw new Error(`Invalid ${field} score`);
      }
      if (typeof score.rationale !== 'string') throw new Error('Missing rationale');
    } catch (error) {
      throw new Error(`Invalid judge JSON for ${testCase.id}: ${String(error)}`);
    }
    const pass = score.relevance >= 0.7 && score.groundedness >= 0.8 && score.citation_correctness >= 0.8 && score.policy_handling >= 0.8;
    results.push({
      id: testCase.id, query: testCase.query, expected_document: testCase.expected_document,
      expected_handoff: expectedHandoff, answer: chat.answer, explanation: chat.explanation,
      citations: chat.citations, handoff: chat.handoff, scores: score, pass,
    });
    console.log(`[${results.length}/${cases.length}] ${pass ? 'PASS' : 'FAIL'} ${testCase.id} relevance=${score.relevance.toFixed(2)} grounded=${score.groundedness.toFixed(2)} citations=${score.citation_correctness.toFixed(2)} handling=${score.policy_handling.toFixed(2)}`);
    await mkdir(path.dirname(outputPath), { recursive: true });
    await writeFile(outputPath, `${JSON.stringify({ complete: false, model, cases: results }, null, 2)}\n`, 'utf8');
  }

  const metrics = ['relevance', 'groundedness', 'citation_correctness', 'policy_handling'] as const;
  const averages = Object.fromEntries(metrics.map((metric) => [metric, results.reduce((sum, result) => sum + result.scores[metric], 0) / results.length]));
  const report = {
    complete: true, generated_at: new Date().toISOString(), model, provider: 'Groq OpenAI-compatible API',
    assistant_base_url: baseUrl, case_count: results.length,
    thresholds: { relevance: 0.7, groundedness: 0.8, citation_correctness: 0.8, policy_handling: 0.8 },
    passed: results.filter((result) => result.pass).length,
    failed: results.filter((result) => !result.pass).length,
    averages, cases: results,
  };
  await mkdir(path.dirname(outputPath), { recursive: true });
  await writeFile(outputPath, `${JSON.stringify(report, null, 2)}\n`, 'utf8');
  console.log(`\nJudge: ${model} via Groq`);
  console.log(`Cases: ${report.case_count}; passed: ${report.passed}; failed: ${report.failed}`);
  console.log(`Average scores: ${JSON.stringify(averages)}`);
  console.log(`Report: ${path.relative(root, outputPath)}`);
  if (report.failed > 0) process.exitCode = 1;
}

await main();

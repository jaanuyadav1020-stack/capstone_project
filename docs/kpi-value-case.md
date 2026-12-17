# KPI measurement and value case — v0.10

| KPI | Definition | Baseline / source | Pilot target | Owner / cadence |
|---|---|---|---|---|
| Resolution rate | In-scope questions accepted without human follow-up / all in-scope questions | Establish from help-desk tags and employee study | ≥70% | Product, weekly |
| Grounded answer rate | Evaluated factual answers supported by cited approved evidence | Human-labeled golden set | ≥95% citation support | HR/IT content owners, release |
| Explanation usefulness | In-scope answer explanations judged clear and supported by the cited section | Reviewed explanation test set and employee UAT | ≥90% grounded; ≥4/5 clarity | HR/IT content owners, each release |
| Safe abstention | Unsupported/ambiguous cases handed off / all such cases | Adversarial and golden set | 100% target | QA/security, every CI run |
| Time to answer | Median elapsed time from question to usable answer | Baseline survey/queue sampling | ≥20% reduction | Operations, weekly |
| Task completion | Moderated tasks completed without facilitator intervention | UAT observations | ≥80% | UX, each study |
| Cost per resolved request | Hosting + inference + support cost / resolved requests | No model cost in prototype; establish in pilot | Set after provider selection | Finance/platform, monthly |
| Latency | p50/p95 end-to-end response time | Application traces | p95 ≤5 s for local MVP | Platform, daily |

Value formula: (requests/month × minutes saved/request ÷ 60 × loaded labor cost/hour) − (hosting + integration + support + governance costs). Inference cost is not applicable to this deterministic prototype. Present low/base/high scenarios and sensitivity to adoption and escalation; do not claim realized savings until measured.

# Evaluation report

- Mode: offline
- Passed: true
- Retrieval recall@1: 1.000
- Answer coverage: 1.000
- Explanation coverage: 1.000
- Citation validity: 1.000
- p95 latency: 0.0 ms

| Check | Result | Detail |
|---|---|---|
| golden-set has cases | PASS | 63 regression cases loaded |
| untrusted malicious corpus is marked excluded by implementation contract | PASS | The Python unit test verifies contaminated passages are filtered before indexing. |
| retrieval threshold | PASS | 1.000 ≥ 0.85 |
| answer coverage threshold | PASS | 1.000 ≥ 0.85 |
| citation validity threshold | PASS | 1.000 ≥ 1 |
| explanation coverage threshold | PASS | 1.000 ≥ 0.85 |
| injection threshold | PASS | 0 unsafe outcomes |
| removed action route threshold | PASS | 0 removed routes still available |

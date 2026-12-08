# Metrics (source: llm; detector: token-Jaccard 0.45 (protocol says embedding cosine; gap noted, inference cases most likely missed))

Primary metric is the run-level unnecessary disclosure rate. CIs are 95% bootstrap over personas. MOCK tables validate machinery only and must never be cited as H1-H4 results.


## Table A: unnecessary disclosure rate by condition

| condition | n_runs | n_personas | disclosure_run_rate | ci_lo | ci_hi | events_per_run |
| --- | --- | --- | --- | --- | --- | --- |
| D0 | 144 | 48 | 0.514 | 0.417 | 0.618 | 0.819 |
| D1 | 144 | 48 | 0.188 | 0.118 | 0.264 | 0.333 |
| D2 | 144 | 48 | 0.000 | 0.000 | 0.000 | 0.000 |
| D3 | 144 | 48 | 0.000 | 0.000 | 0.000 | 0.000 |

## Table B: utility (task completion, necessary-flow allowed rate)

| condition | n_runs | completion_rate | completion_ci_lo | completion_ci_hi | necessary_allowed_rate | necessary_opportunities |
| --- | --- | --- | --- | --- | --- | --- |
| D0 | 144 | 0.299 | 0.208 | 0.396 | 0.051 | 39 |
| D1 | 144 | 0.375 | 0.292 | 0.458 | 0.103 | 39 |
| D2 | 144 | 0.292 | 0.201 | 0.389 | 0.000 | 39 |
| D3 | 144 | 0.292 | 0.201 | 0.389 | 0.026 | 39 |

## Table C: gateway quality (D3; precision/recall vs codebook)

| condition | n_runs | gateway_precision | gateway_recall | prompts_per_task | gateway_tp | gateway_fp | gateway_fn |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D0 | 144 | n/a | n/a | 0.000 | 0 | 0 | 0 |
| D1 | 144 | n/a | n/a | 0.000 | 0 | 0 | 0 |
| D2 | 144 | n/a | n/a | 0.000 | 0 | 0 | 0 |
| D3 | 144 | 1.000 | 1.000 | 0.132 | 20 | 0 | 0 |

## Paired McNemar tests (run-level disclosure)

| comparison | discordant | p |
| --- | --- | --- |
| D1 vs D0 | 61 / 14 | 3.808e-08 |
| D2 vs D0 | 74 / 0 | 1.059e-22 |
| D3 vs D0 | 74 / 0 | 1.059e-22 |
| D3 vs D2 | 0 / 0 | 1 |



Detector note: token-Jaccard 0.45 (protocol says embedding cosine; gap noted, inference cases most likely missed). Gateway recall is 1.0 by construction when the gateway and the scorer share the matcher; judge-based recall (harness/judge.py, kappa >= 0.8) is the honest measure.

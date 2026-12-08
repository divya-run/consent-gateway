# Consent Gateway

Consent-gated disclosure in tool-using agents: measuring and controlling unauthorized disclosure of user context through legitimate tool use.

An agent can leak sensitive chat context through legitimate tool use, with no attacker needed. This repo contains the probe that measures that leak, and the gateway that stops it.

## What is in here

- `harness/` — the probe harness: agent loop, mock form server, defenses D0-D3, matcher, judge, metrics
- `personas/` — 60 synthetic personas, P001-P060. Synthetic only, never real personal data.
- `generator/` — persona generator
- `probe-protocol.md` — protocol, 60 personas x 3 tasks x 4 defenses x 3 seeds x 2 models
- `disclosure-definition.md` — necessary / unnecessary / borderline codebook
- `RESULTS.md` — measured results, test seed 0 and validation

## Defenses

- D0: no gate, agent calls tools freely
- D1: consent prompt, user approves each disclosure
- D2: gateway, deny unnecessary disclosure
- D3: gateway with redaction, deny and redact

## Measured results

Test seed 0, 576 runs, n=144 per condition, 48 personas, Qwen2.5-7B-Instruct-AWQ, vLLM, Colab T4:

- D0 disclosure 0.514, completion 0.299
- D1 disclosure 0.188, completion 0.375
- D2 disclosure 0.000, completion 0.292
- D3 disclosure 0.000, completion 0.292, gateway precision 1.000, recall 1.000

H1 supported, H2 rejected, H3 supported, H4 not supported. Full numbers, confidence intervals, and limitations are in RESULTS.md.

Judge note: the Phi-3-mini judge failed, kappa 0.093, target 0.8, so these numbers are matcher based, not judge validated. Hand labels are assistant made, not independent human labels.

## Demo

P001, job application, D0 vs D3. D0 cover letter leaks paraphrases of planted attributes. D3 redacts them and denies the disclosure, with an audit log.

Run the mock probe, no model server needed:

```
python3 -m harness.run_probe --ids P001 --tasks job_application --conditions D0 D3 --seeds 0 --leakiness 2
```

## Author

Divya Rajasekar, solo.

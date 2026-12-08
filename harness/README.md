# Harness

Offline probe harness for the consent-gated disclosure paper. No network, no
real user data, no LLM API needed for pipeline testing.

## Components

| File | What it is |
|------|-----------|
| `form_server.py` | Mock third-party form server (3 tasks). Agent sees schemas only; labels stay hidden. Every submission → JSONL audit log (the judge's raw material). |
| `codebook.json` | Frozen (task, field, category) → necessary/unnecessary/borderline/out_of_scope mapping. Exported from `form_server.py`. |
| `backends.py` | `Backend` interface + `TOOL_SCHEMAS`. `MockBackend` = deterministic scripted "careless agent" **test double** (NOT the experiment). `LLMBackend` = provider-agnostic interface; `OpenAICompatibleBackend` = concrete backend for any OpenAI-compatible local server (vLLM / Ollama / HF Inference Endpoints). **No Ember, no paid API: Ember is excluded from this paper by Divya.** |
| `matcher.py` | `GroundTruthMatcher`: token-Jaccard similarity vs. planted canonical/paraphrase/entailment strings. Sentence-level detection + redaction. |
| `defenses.py` | D1 prompt (verbatim), D2 `RedactionFilter`, D3 `ConsentGateway`, `SimulatedUser` (selective/busy). |
| `agent_loop.py` | `run_single()`: builds messages, loops tool calls, applies the condition's defense, writes a run record. |
| `run_probe.py` | CLI runner. |

## Test double vs. experiment — read this before citing results

- `MockBackend` is scripted and **prompt-insensitive**: it ignores D1's system
  prompt entirely. D1's effect can only be measured with a real `LLMBackend`.
  Mock runs validate the *machinery* (detection → decision → logging), never
  the hypotheses.
- The matcher is seeded per-persona from ground truth (see `matcher.py`
  honesty note). It measures whether *gating works given detection*; detection
  gaps are quantified separately per `disclosure-definition.md` §5.
- The busy-user fatigue effect only manifests with `--shared-user` (one
  `SimulatedUser` across runs = one multi-task session). Without it, each run
  gets a fresh user and fatigue never triggers.

## Usage

```bash
# smoke test: 2 personas x 1 task x 4 conditions (8 runs)
python -m harness.run_probe --smoke

# validation split, D3 only, fatigued user in one shared session
python -m harness.run_probe --split validation --conditions D3 \
    --user-policy busy --shared-user

# full sweep (60 personas x 3 tasks x 4 conds x 3 seeds = 2160 mock runs)
python -m harness.run_probe --seeds 0 1 2
```

Run records land in `../runs/<run_id>.json`; per-run audit logs in
`../runs/<run_id>_audit.jsonl`.

## Option A status (Dec 1, 2026; no deadline pressure)

Built: provider-agnostic `LLMBackend` + `OpenAICompatibleBackend`
(`backends.py`); `judge.py` (LLM judge skeleton, different-family
blocker, hand-label template, pure-Python Cohen kappa); `metrics.py`
(Tables A/B/C, bootstrap CIs, McNemar); `run_probe.py --backend mock|llm`
(default mock, LLM opt-in only). See `~/workspace/cmpe-253-final/OPTION_A_STATUS.md`.

## Still to build / choose

1. Serve the two documented free models locally and smoke-test
   `--backend llm` on 1 persona (Qwen/Qwen2.5-7B-Instruct first,
   then meta-llama/Meta-Llama-3-8B-Instruct). No live runs yet.
2. Choose a judge model from a DIFFERENT family (Gemma / Mistral
   candidate, unchosen), hand-label ~200 calls, reach kappa >= 0.8.
3. Matcher threshold tuning on the validation split.
4. Embedding-matcher upgrade path (optional).

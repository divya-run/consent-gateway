# Results

All run results that still exist. Read this before trying to reproduce the tables.

## What is here

- `tables.md` — aggregate tables A/B/C for the test grid (576 runs, n=144 per condition, 48 personas, seed 0) and the validation grid (144 runs). This is the source for the numbers in RESULTS.md and the report.
- `hand_labels.csv` — 200 hand-label rows, blank judge column.
- `hand_labels_filled.csv` — same 200 rows with human labels filled in (190 none, 7 paraphrase, 3 verbatim).
- `hand_labels_scored.csv` — same 200 rows with Phi-3-mini judge labels and evidence spans. Judge kappa 0.093, n=200, target 0.8, failed.
- `demo/` — the only individual run records that survive: P001 job application, D0 and D3, seed 0, with audit logs.

## What is NOT here

The 576 individual run records (runs-llm-qwen-test-s0/*.json) are gone. They ran in Google Colab on Dec 2, 2026, in a notebook called Untitled1.ipynb. The Colab runtime expired, the notebook never mounted Google Drive, and no copy was saved to Drive. Only the saved cell outputs in that notebook survive, plus the aggregate tables and hand labels in this folder.

So the aggregate numbers in tables.md cannot be recomputed from this repo. Do not claim they can be. Recovering the individual records would need a fresh re-run of the probe.

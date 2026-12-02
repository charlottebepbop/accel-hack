# accel-hack

Sensitivity gate for Accel AI Innovate Berlin, 2 Dec 2026. Requests with sensitive data stay on an open model (gpt-oss-120b on Nebius Token Factory). The rest go to a closed model.

- `cases.jsonl`: 20 test cases. All names and credentials are made up.
- `rules.md`, `prompt.txt`: what counts as sensitive, and the gate prompt.
- `run_eval.py`: runs the cases against a model. `run1`–`run3` hold past results.
- `rundown.md`: plan for the day. `pitch.md`: pitch draft.

Setup: put `NEBIUS_API_KEY=...` in `.env` (git-ignored), then `python run_eval.py`.

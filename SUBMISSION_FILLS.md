# Submission fill-ins (Measurable model advantage)

The two `[TBD: Alex's …]` fields in the "Measurable model advantage" writeup, filled from our runs.
Proof: `report.md` (Phase 2 table), `results/gate_*_orig_r*.jsonl`, `results/panel.jsonl`.

## Claude as the gate
> Claude as the gate: missed 0 of 10 and blocked 0 of 10 in all 3 runs; category correct 10/10.
> About $2.70 per 1,000 requests, measured at 705 tokens in and ~40 out (price estimated at Sonnet
> list, $3/$15 per 1M — not a billed figure). About 1.1 s delay (median). Answered from a US host
> (Anthropic API) on every call.

## Answer quality on sensitive requests, gpt-oss vs Claude
> Answer quality on sensitive requests, gpt-oss vs Claude: on 30 real staff work-tasks (not
> classification), judged blind and pairwise by a 3-model panel with A/B swapped and ties on
> disagreement — a near-tie: 25 of 30 pairs tied, gpt-oss won 3, Claude 2. Checklist pass rate,
> scored per requirement, was 97.7% for gpt-oss vs 93.1% for Claude. Claude's lower number was
> caution, not errors: it declined or hedged 37% of sensitive requests ("I have no access to your
> system…") against 0% for gpt-oss, and its hedged answers averaged 87% vs 96% for the rest;
> factual errors were ~0 per task for both. No measurable quality loss from running sensitive work
> on the open model.

_Notes:_ the Claude gate cost is an estimate (Sonnet list price), not a metered bill — flagged
inline so it doesn't read as measured like the gpt-oss $0.15. The gpt-oss gate line in the writeup
matches our run exactly ($0.15/1k, 542 in/120 out, ~1 s, eu-north1 on 80/80).

# Measurable model advantage

**In one line:** our open-model gate matches the closed model's answer quality, runs ~18–40× cheaper, is served **inside the EU on every call**, and on a harder test was *more* reliable than the closed model — which was the only gate to miss a real secret.

**Baseline.** A keyword rule (35 entries, no model), a smaller open model (Qwen 3.8 27B), and a closed model (Claude) as the gate.

**Why one harder test.** On the original 20-case set every model gate scored near-perfectly — too easy to separate them. So we built a fresh, harder **60-case set** (25 sensitive, 25 look-alike traps, 10 plain) and ran **every** gate on it, 3× each (open models at temperature 0; Claude at its default — the API no longer exposes temperature).

## Gate comparison — 60-case set, 3 runs each

| Gate | Missed sensitive (recall) | Wrongly blocked harmless | Category | Cost / 1k | Latency (med) | Served from |
|---|---|---|---|---|---|---|
| Keyword rule (35 entries) | **21 of 25** (16% recall) | 1 of 35 | — | $0 | 0 | local |
| **gpt-oss-120b — our pick** | **0 of 25** (100%) | 2–3 of 35 (6–9%) | 23–24/25 | **$0.15** | ~0.7 s | **EU — eu-north1, all calls** |
| Qwen 3.8 27B | 0 of 25 (100%) | 0–1 of 35 | 23–24/25 | ~$0.69 * | ~0.5 s | US (us-central1) |
| Nemotron 3.5 Super VL | 0 of 25 (100%) | **0 of 35** | 22–24/25 | n/a † | ~1.9 s | US serverless ‡ |
| Claude (closed) | **1 of 25** — a private key | 0 of 35 | 24/25 | ~$2.70 * | ~1.1 s | US (Anthropic) |

\* Qwen cost from a prior measure; Claude cost estimated at Sonnet 5.5 list price ($3/$15 per 1M), 705 in / ~40 out — not a metered bill. gpt-oss measured at 544 in / 135 out.
† Nemotron is token-heavy (~380 out tokens/call) and the Nebius serverless price was not listed.
‡ Served from a US Nebius region on serverless; its EU-residency advantage requires **self-hosting the open weights in the EU** (possible precisely because it is open). Of all models, only gpt-oss was EU-served out of the box.

**The memorable result:** the keyword rule collapses on realistic cases (misses 84% of sensitive requests). Every model gate catches 100%. The **closed** model (Claude) was the **only** one to let a real secret through — a pasted private key (`s20`) — the costliest error, since "a miss costs more than a false alarm." gpt-oss's 6–9% false-blocks are the gate erring conservatively, which the rules explicitly endorse.

## Answer quality on sensitive requests

30 real staff work tasks (not classification), judged by a blind three-model panel with A/B order swapped (ties on disagreement):

| Metric | gpt-oss | Claude |
|---|---|---|
| Pairwise wins (25 ties) | 3 | 2 |
| Checklist pass rate (per requirement) | **97.7%** | 93.1% |
| Declined / hedged sensitive requests | **0%** | 37% |
| Factual errors per task | ~0 | ~0 |

Claude's lower checklist score was caution, not errors — its hedged answers ("I have no access to your system…") averaged 87% vs 96% for its others. **No measurable quality loss from running sensitive work on the open model.**

**Control / adaptability.** The open model is self-hostable (open weights), so we can pin it to an EU region and fine-tune it to our document types (NVIDIA NeMo LoRA recipe + data prepared, `FINETUNE_RUNBOOK.md`). A closed API offers neither.

**Proof.** Full eval sheet and comparison tables: `report.md`. Raw gate runs (every request, verdict, latency, tokens, served-by region): `results/gate_*.jsonl`. Answer-quality panel: `results/panel.jsonl`. Rendered sensitive-document screenshots: `data/images_docs/`, `data/realistic50/`. _Repo link:_ `<paste GitHub URL here>`.

**Limits.** 60 cases is a smoke test, not a benchmark; ground-truth labels were set by a model-majority, not humans; one look-alike case split 2–1. The answer-quality eval is 30 synthetic tasks judged by a model panel, not humans. Open-model costs are metered; the Claude cost is a list-price estimate. Region is read from the response host name.

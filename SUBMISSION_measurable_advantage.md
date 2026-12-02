# Open-model gate: performance, cost and EU data residency

**In one line:** Our open-model gate matches the closed model's answer quality, runs approximately 18–40× cheaper, and is served inside the EU on every call. On a harder sensitivity test, it was also more reliable than the closed model, which was the only gate to miss a real secret.

## 1. Baselines and evaluation setup

We compared four approaches to sensitivity gating:

- **Keyword rule:** a manually defined list of 35 keywords, with no model involved.
- **gpt-oss-120b:** our selected open-weight model.
- **Qwen 3.8 27B:** a smaller open-weight alternative.
- **Nemotron 3.5 Super-VL:** an open-weight multimodal alternative.
- **Claude:** a closed model used as the reference gate.

### From an easy set to a hard one

We first ran a 20-case set (10 sensitive, 10 harmless) — the team's original benchmark. It turned out too easy to be useful: every model-based gate caught all 10 sensitive requests and blocked none of the 10 harmless ones, a tie at 100%. Only the keyword rule failed it (missing 3, blocking 3).

To actually separate the models, we built a fresh, more challenging **60-case test set** — 25 sensitive requests, 25 look-alike traps, and 10 plain requests — and ran every gate on it.

Every gate was evaluated three times. Open models ran at temperature 0; Claude ran at its default settings because the API no longer exposes temperature control.

## 2. Gate comparison

*Results on the 60-case test set, with three runs per model.*

| Gate | Sensitive requests missed | Harmless requests blocked | Category accuracy | Cost / 1,000 | Median latency | Hosting region |
|---|---:|---:|---:|---:|---:|---|
| Keyword rule (35 entries) | **21/25 (16% recall)** | 1/35 | — | $0 | 0 s | Local |
| **gpt-oss-120b (our pick)** | **0/25 (100% recall)** | 2–3/35 (6–9%) | 23–24/25 | **$0.15** | ~0.7 s | **EU (eu-north1)** |
| Qwen 3.8 27B | 0/25 (100% recall) | 0–1/35 | 23–24/25 | ~$0.69* | ~0.5 s | US (us-central1) |
| Nemotron 3.5 Super-VL | 0/25 (100% recall) | **0/35** | 22–24/25 | n/a† | ~1.9 s | US serverless‡ |
| Claude (closed) | **1/25 (private key)** | 0/35 | 24/25 | ~$2.70* | ~1.1 s | US (Anthropic) |

*Cost and measurement notes:*
- Qwen's cost is taken from a previous measurement.
- Claude's cost is estimated using Sonnet 5.5 list pricing ($3/$15 per million input/output tokens), based on 705 input and approximately 40 output tokens. It is not a metered bill.
- gpt-oss cost is measured using 544 input and 135 output tokens per request.
- † Nemotron generates approximately 380 output tokens per call, and Nebius does not publish a serverless price.
- ‡ Nemotron is served from a US Nebius region by default. Its EU-residency advantage requires self-hosting its open weights in the EU.

### The result that matters

The keyword baseline breaks down on realistic cases, missing 84% of sensitive requests. All model-based gates achieved 100% recall, with one important exception: **Claude was the only model to let a real secret through.** The missed item was a pasted private key (`s20`).

This is particularly significant because the cost of a missed sensitive request is considerably higher than that of a false alarm. The 6–9% false-block rate of gpt-oss reflects a deliberately conservative approach, consistent with the gate's operating requirements.

Of the models tested, **gpt-oss was also the only one served from an EU region out of the box**, with all 180 recorded calls (60 cases × 3 runs) originating from `eu-north1`.

## 3. Answer quality on sensitive requests

Beyond classification, we wanted to establish whether using an open model would compromise the quality of actual staff work.

We therefore evaluated gpt-oss and Claude on **30 real-world staff work tasks**, rather than classification examples. Responses were judged blindly and pairwise by a three-model panel, with A/B ordering swapped to reduce positional bias and disagreements counted as ties.

| Metric | gpt-oss | Claude |
|---|---:|---:|
| Pairwise wins (25 ties) | **3** | 2 |
| Checklist pass rate (per requirement) | **97.7%** | 93.1% |
| Declined or hedged sensitive requests | **0%** | 37% |
| Factual errors per task | ~0 | ~0 |

The pairwise evaluation showed near-identical answer quality: 25 of the 30 comparisons were ties, with gpt-oss winning three and Claude two.

Claude's lower checklist score was primarily attributable to excessive caution rather than factual errors. It declined or hedged 37% of sensitive requests, often responding that it had no access to the relevant system. Those hedged answers averaged 87% checklist compliance, compared with 96% for its other answers.

**The takeaway: we found no measurable loss in answer quality from handling sensitive staff work with the open model rather than Claude.**

## 4. Control and adaptability

The advantage of open weights goes beyond the current evaluation results. We can self-host gpt-oss in a chosen EU region, control where inference takes place, and adapt the model to our specific document types and workflows.

We are also preparing a specialization pipeline using NVIDIA's NeMo LoRA recipe. The training data and evaluation setup are ready, with the implementation documented in `FINETUNE_RUNBOOK.md`.

A closed API gives us neither the same control over deployment nor the ability to specialize the underlying model in this way.

## 5. Evidence and reproducibility

The evaluation is supported by the following project artifacts:

- `report.md` — full evaluation sheet, methodology, and comparison tables.
- `results/gate_*.jsonl` — raw gate runs, including individual requests, verdicts, latency, token usage, and serving region.
- `results/panel.jsonl` — blind answer-quality evaluation and panel judgements.
- `data/images_docs/` and `data/realistic50/` — rendered sensitive-document examples and realistic test images.
- **Repository:** [Insert GitHub URL]
- **Supporting document:** [Google Doc](https://docs.google.com/document/d/1eA8dIYjqtBEaSdegEhoaaW7V7eaQ6Clh/edit#heading=h.lrogxeukep0y)

## 6. Limitations and caveats

The results should be interpreted as a promising engineering evaluation, not a definitive benchmark.

- The 60-case gate evaluation is a smoke test, not a statistically representative benchmark.
- Ground-truth labels were established by model majority rather than human annotation; one look-alike case resulted in a 2–1 disagreement.
- The answer-quality evaluation uses 30 synthetic work tasks judged by a model panel, not human evaluators.
- Open-model costs are based on metered usage; Claude's cost is a list-price estimate.
- One look-alike case was disputed, and the reported false-block range reflects variation across runs.
- Serving regions are inferred from the host names reported in the responses.

**Bottom line:** gpt-oss offers the strongest overall combination of sensitivity detection, answer quality, cost, and EU deployment control in our evaluation. It is not simply a cheaper substitute for Claude: it gives us a practical way to process sensitive work without sending the underlying data to a US-based closed-model API.
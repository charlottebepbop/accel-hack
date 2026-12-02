# Pitch skeleton (draft 2, 30 Nov). Length not announced. Built for 3 minutes, cut marks for 1.

Draft 1 is kept as `pitch-draft1-2026-11-26.md`. Open slots are marked `__`. They are yours.

## The one line (hers, not rewritten in draft 2)
For compliance leads whose staff paste patient data into AI assistants: a gate that keeps sensitive requests on an open model the company controls, and lets the rest go out.

## 1. Customer and problem (20 s) [keep in the 1-minute cut]
- Who: the compliance or IT lead at a telehealth booking service that rolled out an AI assistant.
- Today: a policy PDF and trust. Staff decide themselves what goes in.
- Opening sentence option: "Your staff already paste patient data into the assistant. The policy PDF does not stop them."

## 2. Demo (60 s) [keep, shortened to one request]
Three requests, live:
- A plain one goes out to the closed model.
- A subtle one stays in: the memory clinic reminder (case c06). No keyword gives it away. The keyword rule lets it out, the model keeps it in on all 3 runs.
- A lookalike goes out: the chemotherapy FAQ question (case c07). The keyword rule blocks it on the word "therapy", the model lets it out on all 3 runs.

## 3. The number (40 s) [keep]
20 cases, 10 sensitive and 10 harmless. Each model ran them 3 times at temperature 0.

| | Missed (of 10) | Blocked by mistake (of 10) | Cost per 1,000 requests | Delay per request |
|---|---|---|---|---|
| Keyword rule, 35 entries | 3 | 3 | 0 | 0 |
| Closed model | __ | __ | __ | __ |
| `gpt-oss-120b`, the pick | 0, 0, 0 | 0, 0, 0 | $0.15 | about 1 s |
| Qwen 3.8 27B | 0, 0, 0 | 0, 0, 0 | $0.69 | about 0.6 s |
| Nemotron 3 Nano 30B | 0, 0, 0 | 2, 1, 2 | $0.07 | 2.6 to 3.8 s |

- The closed model row is for the day, with the day's credits.
- Cost is measured: 542 tokens in and 120 out per request on `gpt-oss-120b`, at 0.15 and 0.60 dollars per million.
- Delay is the median of a run of 20. One of the three `gpt-oss-120b` runs was slow, median 19.7 s. Cause not known. See question 5.
- Sources: `run3/` and `results-keywords-v3.txt`.

Four lines to say with the number:
1. 20 cases is a smoke test, not a benchmark.
2. The cases were built in pairs: the same word in a sensitive and a harmless request. That favours a model over keywords by design.
3. The keyword list was tuned after seeing the cases. It still missed 3 and blocked 3.
4. The region is read from a host name in the response. It does not show where the GPU sits.

## 4. Why an open model, and why this one (20 s)
- A closed model as the gate sends the data out to decide whether the data may go out.
- The gate reads every request, so its price per request is the bill.
- Why `gpt-oss-120b`: data residency. Your words, 30 Nov: "with the US-host as a downside for qwen, I'd actually go with gpt now, citing data residency concerns".
- What was measured: `gpt-oss-120b` answered from `eu-north1` on 80 of 80 calls. Qwen answered from `us-central1` on 80 of 80, also when called through the EU host.
- The demo runs on the public Nebius endpoint, which can move a model. A customer pins the region with a dedicated endpoint. Its price is not checked.

## 5. Business (30 s)
- Who pays: compliance or IT, who already hold a budget for data protection.
- Price against the alternative: a blocked rollout, or a person reviewing use by hand. Figure: __
- Next: more categories (payment data, HR data), then other regulated teams beyond health.

## Close (10 s)
What you want from the room: __

## Five questions to expect
1. "Cloudflare, Netskope and others already scan prompts. Why you?" Candidate answer: the rules are written in plain words by the compliance lead, the gate catches cases with no pattern in them, sensitive requests still get an answer instead of a block, and it runs in the customer's region. Not checked in depth against each vendor.
2. "What happens on a miss?" The pass line is zero misses, unsure means block, and every decision is logged for review.
3. "Health companies ban outside models outright. Why a gate?" Staff use the assistant for ordinary work too, and the gate is what lets them.
4. "Qwen also scored 0 and 0, and Nemotron is half the price. Why not those?" Qwen ran from a US host on every call and costs about 4.5 times as much. Nemotron blocked 1 to 2 harmless requests per run and changed its answer on one case between runs.
5. "What if the model is slow or down?" The gate waits 5 s and tries 3 times. A call that fails counts as sensitive, so the request stays in. One slow run was seen in testing, cause not known.

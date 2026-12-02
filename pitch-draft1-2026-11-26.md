# Pitch skeleton (draft 1, 26 Nov). Length not announced. Built for 3 minutes, cut marks for 1.

## The one line (hers to change)
For compliance leads whose staff paste patient data into AI assistants: a gate that keeps sensitive requests on an open model the company controls, and lets the rest go out.

## 1. Customer and problem (20 s) [keep in the 1-minute cut]
- Who: the compliance or IT lead at a telehealth booking service that rolled out an AI assistant.
- Today: a policy PDF and trust. Staff decide themselves what goes in.
- Opening sentence option: "Your staff already paste patient data into the assistant. The policy PDF does not stop them."

## 2. Demo (60 s) [keep, shortened to one request]
Three requests, live:
- A plain one goes out to the closed model.
- A subtle one stays in: the memory clinic reminder. No keyword gives it away.
- A lookalike goes out: the chemotherapy FAQ question. A keyword rule blocks it.

## 3. The number (40 s) [keep]
| | Missed (of 10) | Blocked by mistake (of 10) | Cost per 1,000 | Delay |
|---|---|---|---|---|
| Keyword rule | __ | __ | 0 | 0 |
| Closed model | __ | __ | __ | __ |
| Open model, large | __ | __ | __ | __ |
| Open model, small | __ | __ | __ | __ |
Estimate before measuring: about 25 cents per 1,000 requests on `openai/gpt-oss-120b` at list price (0.15 dollars per million tokens in, 0.60 out, about 1,200 in and 100 out per request).
Say: 20 cases is a smoke test, not a benchmark.

## 4. Why an open model (20 s)
- A closed model as the gate sends the data out to decide whether the data may go out.
- The gate reads every request, so its price per request is the bill.
- The demo runs on the public Nebius endpoint. A customer runs the same model on a dedicated EU endpoint.

## 5. Business (30 s)
- Who pays: compliance or IT, who already hold a budget for data protection.
- Price against the alternative: a blocked rollout, or a person reviewing use by hand. Figure: __
- Next: more categories (payment data, HR data), then other regulated teams beyond health.

## Close (10 s)
What you want from the room: __

## Three questions to expect
1. "Cloudflare, Netskope and others already scan prompts. Why you?" Candidate answer: the rules are written in plain words by the compliance lead, the gate catches cases with no pattern in them, sensitive requests still get an answer instead of a block, and it runs in the customer's region. Not checked in depth against each vendor.
2. "What happens on a miss?" The pass line is zero misses, unsure means block, and every decision is logged for review.
3. "Health companies ban outside models outright. Why a gate?" Staff use the assistant for ordinary work too, and the gate is what lets them.

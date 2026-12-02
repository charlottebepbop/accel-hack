# Pitch skeleton (draft 3, 30 Nov evening). Length not announced. Built for 3 minutes, cut marks for 1.

Draft 1 is `pitch-draft1-2026-11-26.md`, draft 2 is `pitch-draft2-2026-11-30.md`. Open slots are marked `__`. They are yours.
Draft 3 adds the product shape you agreed on 30 Nov and the market research (`reports/AI sensitivity routing market.md`). Tags: [IND] independent, [VEN] vendor-funded.

## The one line (hers, 30 Nov evening: the log leads, because that is what the compliance lead pays for)
Long, names the pain:
> For compliance leads whose staff paste patient data into AI tools: a log of every request and where it went. Sensitive ones stay on an open model, the rest go out as usual.

Short, if time is tight:
> Compliance leads get a log of every AI request and where it went. Sensitive ones stay on an open model, the rest go out.

Pick on the spot. Earlier version kept in `pitch-draft2-2026-11-30.md`.

If a judge asks "why not replace Claude and ChatGPT with the open model?": "We're not a model provider. We decide which model is allowed to see each request." Open models trail frontier quality (Menlo: 9 to 12 months), staff route around a weaker tool (IW Köln: 29.1% bring their own), and only the sensitive slice takes the quality hit.

## 1. Customer and problem (20 s) [keep in the 1-minute cut]
- Who: the compliance or IT lead at a telehealth booking service that rolled out an AI assistant.
- Today: a policy PDF and trust. Staff decide themselves what goes in.
- Opening sentence option: "Your staff already paste patient data into the assistant. The policy PDF does not stop them."
- Evidence for the room (pick one):
  - 29.1% of German employees who use AI at work use tools their employer did not give them. IW Köln, Sep 2026, ~5,000 employees [IND].
  - In health care, 89% of GenAI policy violations involve regulated patient data, against 31% across industries. Netskope 2026 [VEN].
- Why blocking fails: shadow AI is highest where employers push AI skills (44.5% vs 21.3%, IW Köln [IND]). In Australia, one child-protection worker's ChatGPT paste led the regulator (OVIC) to order AI tools blocked for the whole team. That forced block is what a care compliance lead fears.
- The real pain: "we suspect it and cannot prove what left." Gartner: 69% of security leaders suspect prohibited GenAI use [IND].
- What changes: staff keep their own AI tools. The tools call the router (an OpenAI-compatible endpoint). Sensitive requests are answered on the open model, the rest go to the closed model, and every request is logged.

## 2. Demo (60 s) [keep, shortened to one request]
Agreed demo moment (30 Nov): one sensitive request answered on gpt-oss, one harmless request sent to Claude, both rows land in the log with category and cost. End on the log screen, the buyer's screen.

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
- Before the pitch: switch on Zero Data Retention on the demo account. Nebius keeps inputs by default (legal quick guide). Confirm gpt-oss still answers from `eu-north1`.
- Why answer instead of redact: when the sensitive fact *is* the task (a care note needs the diagnosis), redaction breaks the task.
- Answer quality on the sensitive slice: __ (5 cases, gpt-oss vs Claude, on the day).

## 5. Business (30 s)
- Market: Gartner sizes "AI usage control" at $749M in 2027, +73% a year [IND, via trade press].
- Demand signal: 8 acquisitions of AI security startups, over $2B in 18 months (Forrester). Blocking and redaction are now bundled into security platforms. Answering privately is not.
- Who pays: security buys enforcement tools. Privacy and legal own AI governance (22% each, IAPP [IND]). In a German care provider one person often holds IT, data protection and compliance. That last point is inference.
- Price anchors: comparable tools list at $8.50 to $13.60 per user per month, 50 to 200-seat minimums (AWS Marketplace).
- Pricing model: per staff member. Your words, 30 Nov: "it's predictable and simple enough to be effectively communicated to buyers. That is assuming staffs have their own laptop". No figure yet.
- If a judge asks about care homes, where staff share devices: "For providers without one laptop per person, we'd price per site."
- Next: more categories (payment data, HR data), then other regulated teams beyond health.

## Close (10 s)
What you want from the room: a builder who wants to found in the future, as a peer to swap ideas with.

> If you're a builder who wants to found something one day, come find me after. [C] I'd like to swap ideas.

Built from your answers, 30 Nov. `[C]` marks the part you did not say: keep it or cut it.

## Questions to expect (updated with the research)
1. "LiteLLM, Cloudflare, Netskope already handle this. Why you?" Everyone else blocks, redacts, warns or points the user to another tool. Only LiteLLM and Portkey can reroute, on regex or a fallback rule, and only for API traffic. Yours decides with a model, answers in place and logs it. The switch is easy to copy. The rules in plain words, failing closed and the audit log are the parts to defend. Closest European one to watch: Nexos.ai, a gateway that says it will add private models for sensitive data.
2. "What happens on a miss?" The pass line is zero misses, unsure means block, and every decision is logged for review. A miss leaks to the closed model. A false block costs answer quality, not access.
3. "Health companies ban outside models outright. Why a gate?" Bans leak (Samsung re-banned after 3 leaks in 3 weeks; IW Köln: bans mainly hit engaged staff). The gate gives a sanctioned path that still works on sensitive tasks.
4. "Open-weight adoption is falling (Menlo: 19% to 11%)." Menlo asked US firms which workloads they chose to run on open models. Here nobody picks the open model, the router does, and only for the sensitive slice. Buyers want the privacy without running open models themselves.
5. "EU hosting does not make this GDPR or § 393 SGB V compliant." Correct. It removes the US transfer question and most CLOUD Act exposure. An Art. 9 basis, a DPIA and § 203 confidentiality contracts stay with the customer. § 393 also needs a C5 attestation and a German establishment, Nebius not checked. The log is input for the DPIA, not a certificate.
6. "OpenAI and Anthropic offer EU residency now." With exclusions: OpenAI excludes CPU processing and metadata; Anthropic offers Europe only via AWS Bedrock and Google Vertex. Microsoft France told the French Senate under oath it cannot guarantee French data stays out of US hands.
7. "The AI Act forces this." Do not claim it. The 2026 Omnibus moved high-risk rules to Dec 2027 and softened Art. 4. GDPR and health law are the drivers.
8. "Qwen also scored 0 and 0, and Nemotron is half the price. Why not those?" Qwen ran from a US host on every call and costs about 4.5 times as much. Nemotron blocked 1 to 2 harmless requests per run and changed its answer on one case between runs.
9. "What if the model is slow or down?" The gate waits 5 s and tries 3 times. A call that fails counts as sensitive, so the request stays in. One slow run was seen in testing, cause not known.
10. "Will you keep building this?" "I'd keep going if the answer-quality check holds." (Your words, 30 Nov.) The check is the 5 sensitive cases, gpt-oss vs Claude, run on the day.

Not in the research, answer from your own numbers: latency and cost per request at volume, willingness to pay in European care providers. No buyer survey asks for "answer privately instead of block" yet. It is your bet, say so if asked.

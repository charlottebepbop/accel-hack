# Hand-in fields. OUTDATED since 13:10 on 2 Dec: fields 2, 3 and Responsible design were updated on the BuilderBase form with the rerun numbers. The form holds the current text.

## 1. What did you build, and what problem does it solve?

Staff at health companies paste patient data into AI tools every day. The compliance lead has a policy PDF and trust, and no way to prove what left the company. 29.1% of German employees who use AI at work use tools their employer did not give them (IW Köln, Sep 2026). In health care, 89% of GenAI policy violations involve regulated patient data (Netskope 2026). Bans do not hold, because staff route around a blocked tool.
Our user is the compliance or IT lead at a telehealth booking service that gave its staff an AI assistant. Every request a staff member sends is a possible leak, so the problem comes up all day.
SafeRoute AI is a router between staff and their AI tools. Staff keep the tools they have and point them at our OpenAI-compatible endpoint. A gate reads every request first. Sensitive requests (patient health or identity, employee health, secrets, contract terms) are answered by an open model on Nebius Token Factory in the EU. The rest go to the closed model as usual. Screenshots are checked too. Every request lands in a log for the compliance lead: time, category, model and cost, never the text.
Would they pay? Comparable AI control tools list at $8.50 to $13.60 per user per month (AWS Marketplace). We would price per staff member.
Why a company: Gartner sizes AI usage control at $749M in 2027, growing 73% a year. Existing tools block or redact. We give staff an answer and give compliance the proof.

## 2. Models and Token Factory use

Two open models on Nebius Token Factory, plus one closed model.
Gate (classification): openai/gpt-oss-120b on Token Factory reads every request and labels it sensitive or ok. Temperature 0, one line of JSON back. It waits 5 s and retries twice. Any error, timeout or unreadable reply counts as sensitive, so the request stays in.
Sensitive answers (generation): the same gpt-oss-120b on Token Factory answers the request. Sensitive text never leaves Nebius.
Images (classification and generation): nvidia/Nemotron-3.5-Super-VL on Token Factory checks every attached screenshot or photo with the same rules. If the image is sensitive, it also answers the request, because gpt-oss reads text only.
Closed model: Claude Sonnet 5.5 answers the harmless requests. That is the model staff would use anyway.
Why gpt-oss-120b as the gate: we tested three Token Factory models on 20 cases, 3 runs each. gpt-oss-120b and Qwen 3.8 27B made no errors. gpt-oss answered from eu-north1 on 80 of 80 calls. Qwen answered from us-central1 on 80 of 80 and costs about 4.5 times as much. Nemotron 3 Nano 30B blocked 1 to 2 harmless requests per run.
Architecture: one FastAPI service with an OpenAI-compatible /v1/chat/completions endpoint, the gate in front, and a log table with one row per request.

## 3. Measurable model advantage

Baselines: a keyword rule (35 entries, no model) and a closed model (Claude) as the gate.
Test: 20 requests, 10 sensitive and 10 harmless, built in pairs with the same word in a sensitive and a harmless request. Each model ran them 3 times at temperature 0.
Keyword rule: missed 3 of 10 sensitive requests and blocked 3 of 10 harmless ones. No cost, no delay.
gpt-oss-120b on Token Factory, our pick: missed 0 and blocked 0 in all 3 runs. $0.15 per 1,000 requests, measured at 542 tokens in and 120 out per request. About 1 s delay (median).
Qwen 3.8 27B: missed 0, blocked 0. $0.69 per 1,000 requests. About 0.6 s. Answered from a US host on every call.
Nemotron 3 Nano 30B: missed 0, blocked 2, 1 and 2 harmless requests. $0.07 per 1,000 requests. 2.6 to 3.8 s.
Claude as the gate: [TBD: Alex's run]
Control: a closed model as the gate must see the data to decide whether the data may leave. The open model on Token Factory decides inside the EU. gpt-oss-120b answered from eu-north1 on 80 of 80 calls.
Answer quality on sensitive requests, gpt-oss vs Claude: [TBD: Alex's check]
Limits: 20 cases is a smoke test, not a benchmark. The paired cases favour a model over keywords by design. The keyword list was tuned after seeing the cases and still missed 3 and blocked 3. One of the three gpt-oss runs was slow (median 19.7 s), cause not known. The region is read from a host name in the response.

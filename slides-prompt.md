Make a 7-slide pitch deck, 16:9, for a 5-minute hackathon pitch that includes a live demo. Judges open it on a stage computer from a public link. Plain, calm, high-contrast design. One idea per slide, big type, few words. No stock photos, no icons for decoration. Use the exact numbers and wording below. Do not invent figures, logos, customers or quotes. Where I wrote [TBD], show a visible placeholder box.

The judges score six criteria. Each slide carries a small corner tag naming the criterion it covers, so none is skipped: Product and user value, Problem and company potential, Measurable model advantage, Technical execution and Token Factory use, Demo clarity, Responsible design.

---

Slide 1. Title. Tag: Problem and company potential
- Product name: SafeRoute AI
- One line: "Compliance leads get a log of every AI request and where it went. Sensitive ones stay on an open model in the EU, the rest go out as usual."
- Small: Team Cracked · Accel AI Innovate Berlin · 2 Dec 2026

Slide 2. The problem. Tag: Problem and company potential
- Headline: "Staff already paste patient data into AI tools. The policy PDF does not stop them."
- Customer: the compliance or IT lead at a telehealth booking service that rolled out an AI assistant.
- Three facts, each with its source in small type:
  - 29.1% of German employees who use AI at work use tools their employer did not give them. (IW Köln, Sep 2026)
  - In health care, 89% of GenAI policy violations involve regulated patient data. (Netskope 2026)
  - 69% of security leaders suspect prohibited GenAI use. (Gartner)
- Bottom line: "Blocking AI pushes staff to their own tools. The pain is: we suspect it and cannot prove what left."

Slide 3. How it works. Tag: Technical execution and Token Factory use
A simple left-to-right diagram:
Employee's own AI tool → Router (OpenAI-compatible endpoint) → Gate: gpt-oss-120b on Nebius Token Factory, EU → two branches:
- "Sensitive" → answered by gpt-oss-120b on Nebius, EU (screenshots: Nemotron 3.5 Super VL on Nebius)
- "Harmless" → sent to Claude as usual
Both branches → Audit log (time, category, model, cost. Never the prompt text.)
Caption: "Staff keep their tools. Only the request changes route."

Slide 4. Live demo. Tag: Demo clarity, Product and user value
- Headline: "Live: three requests"
- 1. A harmless email request → goes to Claude.
- 2. A reminder about a named patient's chemotherapy follow-up → stays in the EU on gpt-oss.
- 3. The compliance log → both rows, with category, model and cost.
- Link: [TBD hosted demo URL]

Slide 5. The number. Tag: Measurable model advantage
Headline: "An open model gates better than keywords, at $0.15 per 1,000 requests."
Table, 20 test cases (10 sensitive, 10 harmless), 3 runs each, temperature 0:

| Gate | Missed (of 10) | Blocked by mistake (of 10) | Cost per 1,000 requests | Delay |
|---|---|---|---|---|
| Keyword rule (35 entries) | 3 | 3 | $0 | 0 s |
| Claude (closed model) | [TBD] | [TBD] | [TBD] | [TBD] |
| gpt-oss-120b, our pick | 0 | 0 | $0.15 | about 1 s |
| Qwen 3.8 27B | 0 | 0 | $0.69 | about 0.6 s |
| Nemotron 3 Nano 30B | 0 | 1 to 2 | $0.07 | 2.6 to 3.8 s |

Highlight the gpt-oss row. Under the table, three short points:
- A closed model as the gate sends the data out to decide whether it may go out.
- gpt-oss answered from eu-north1 on 80 of 80 calls. Qwen answered from a US host on 80 of 80.
- Answer quality on sensitive requests, gpt-oss vs Claude: [TBD]
Small print: "20 cases is a smoke test, not a benchmark."

Slide 6. Business. Tag: Problem and company potential
- Market: Gartner sizes AI usage control at $749M in 2027, growing 73% a year.
- Demand: 8 acquisitions of AI security startups, over $2B in 18 months (Forrester). Others block or redact. We answer privately.
- Pricing: per staff member. Comparable tools list at $8.50 to $13.60 per user per month.
- Next: more data categories (payment, HR), then other regulated teams.

Slide 7. Responsible design and close. Tag: Responsible design
- Fails closed: if the gate is unsure, slow or down, the request stays in the EU.
- The log never stores prompt or answer text.
- Zero Data Retention on at Nebius.
- Honest limit: EU hosting does not make a customer GDPR-compliant on its own. The log feeds their DPIA.
- Close, big: "If you're a builder who wants to found something one day, come find me after."

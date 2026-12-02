# Rundown, Wed 2 Dec (built 1 Dec against the rubric, cut to 2 people 2 Dec)

Submissions close 15:00. Freeze at 13:30. Submit by 14:30.

## Team: 2 (Charlotte and Alex). Trung is out.

| Person | Owns | Hands over at 13:30 |
|---|---|---|
| Charlotte | The gate (you write it), the router, the pitch. Product calls. | Gate wired into the endpoint, pitch with no `__` |
| Alex | The evidence: closed-model row, answer-quality check. Then the log screen. | Two filled rows in the pitch table, log screen live |

- Trung's plumbing moves to you. Build the router and log table with a coding agent. You still write the gate function yourself (skills goal).
- Start from an empty repo. Do not paste in `free-model-aggregator` until the organisers answer on pre-written code.
- Share with Alex: `cases.jsonl`, `run_eval.py`, `rules.md`, `prompt.txt`, results files. Not `pitch.md`.

## Alex's role (propose in person at 08:30)
He owns the evidence, you own the product. Fits his research background and the 20% "measurable model advantage" score.
1. Closed-model row (08:45–10:30): the 20 cases with Claude as the gate, 3 runs, same 4 numbers (misses, wrong blocks, cost, delay).
2. Answer-quality check (10:30–12:00): 5 sensitive cases answered by gpt-oss and Claude, scored blind.
3. Log screen (12:00–12:45): one plain page over the log table. Only if he is happy to code with an agent. If not, you build it and he writes the demo script.
4. On stage: he takes the judges' method questions.

Rubric: product works 25 | company potential 20 | measurable model advantage 20 | Token Factory use 20 | demo 10 | responsible 5.

| Time | Block | Who | Rubric | Done when |
|---|---|---|---|---|
| 08:00–08:30 | Check in. Ask organisers: hand-in format, pitch length, is pre-written code allowed. Switch on ZDR on Nebius, confirm gpt-oss answers from eu-north1. | Charlotte | 20 Token Factory, 5 responsible | 3 answers written down. ZDR on. |
| 08:30–08:45 | Brief: product in one line, rubric, who owns what. | Both | - | Each can say their 13:30 deliverable. |
| 08:45–10:00 | Gate function: your prompt plus `verdict()` as one function. Fail closed after 5 s and 2 retries (your `run_eval.py` settings). | Charlotte | 20 Token Factory, 5 responsible | Function returns sensitive or ok on 3 test cases. |
| 08:45–10:30 | Closed-model row: run the 20 cases on Claude as the gate, 3 runs. Same 4 numbers. | Alex | 20 model advantage | Row filled in the pitch table. |
| 10:00–12:00 | Router with an agent: OpenAI-compatible endpoint, gate decides, sensitive goes to gpt-oss, rest to Claude, every request written to a log table. | Charlotte | 25 product, 20 Token Factory | One curl call routes both ways and adds 2 log rows. |
| 10:30–12:00 | Answer-quality check: 5 sensitive cases, gpt-oss vs Claude, scored blind on one simple scale. | Alex | 20 model advantage | 5 pairs scored, one sentence of result. |
| 12:00–12:30 | Lunch. Fill the pitch slots with Alex's two results. | Both | 20 company potential | Alex's rows are in pitch.md. |
| 12:00–12:45 | Log screen: one page, one row per request with time, category, model, cost. This is the buyer's screen. | Alex (or Charlotte) | 25 product, 10 demo | Demo requests show up live. |
| 12:30–13:30 | Fix what broke. Run the 3 demo requests 5 times. Finish pitch slots (product line, customer, pricing). | Charlotte | 25 product, 20 company potential | 5 clean runs in a row. No `__` left in pitch.md. |
| 13:30 | **Freeze.** No new features. | Both | - | - |
| 13:30–14:15 | Rehearse the pitch twice with a timer. Alex times. Record a backup video of the demo (screen recording, you drive). | Both | 10 demo | Fits the length. Video saved. |
| 14:15–14:30 | Submit. | Charlotte | - | Confirmation on the portal. |
| 14:30–15:00 | Buffer. | - | - | - |

## Cut order if late
1. Log screen styling (a plain table is fine).
2. Answer-quality check down to 3 cases.
3. Closed-model row down to 1 run.
4. Log screen becomes a SQL query or a terminal printout shown on screen.
Never cut: the router working live, and the log rows.

## Tonight (30 min max)
- Pick the 5 answer-quality cases and the scoring scale, so Alex can start at 08:45 if he says yes.
- Check the Anthropic credit works with one call.
- Have the router prompt for the coding agent ready (endpoint shape, log columns), so 10:00 is not spent planning.

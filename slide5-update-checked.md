# Slide 5 update, Alex's proposal checked against his result files

Checked 2 Dec 14:10 against `~/Documents/accel-hack-alex/results/gate_*_synth_r*.jsonl` (60 cases, 3 runs each).
Counts, delays and hosts in the table match the files. Three things did not, and are fixed below:
1. Claude cost. Alex used Sonnet list price ($3/$15), which gives $2.86, not his ~$2.70. The router and slide 6 use the $2/$10 price Charlotte verified. At $2/$10 the files give $1.91. So the ratio is about 12 times, not 18. The headline keeps "a twelfth".
2. gpt-oss cost. The files give $0.16 per 1,000, not $0.15.
3. Callout line on the 20-case set. gpt-oss got 1 case wrong in run 3 of 3, so "every model gate was perfect" is false. Qwen was not run on that set.

---

Update the existing SafeRoute AI deck. Keep the design, fonts and corner tags. Change only slide 5. Use the exact numbers below and do not invent any.

## Slide 5 (the gate table). Tag stays: Measurable model advantage

Headline: "An open model gates as well as Claude, at a twelfth of the cost."
Subtitle: "60 test cases (25 sensitive, 25 look-alike traps, 10 plain), 3 runs each. Open models at temperature 0, Claude at default settings."

Table. Keep the gpt-oss row highlighted.

| Gate | Missed (of 25) | Blocked by mistake (of 35) | Cost per 1,000 requests | Median delay | Hosting |
|---|---|---|---|---|---|
| Keyword rule (35 entries) | 21 | 1 | $0 | 0 s | Local |
| Claude (closed model) | 1 | 0 | $1.91 | about 1.1 s | US |
| gpt-oss-120b, our pick | 0 | 2 to 3 | $0.16 | about 0.7 s | EU (eu-north1) |
| Qwen 3.8 27B | 0 | 0 to 1 | about $0.69 | about 0.5 s | US |
| Nemotron 3.5 Super VL | 0 | 0 | n/a † | about 1.9 s | US ‡ |

Under the table, these lines only:
- A closed model as the gate sends the data out to decide whether it may go out.
- Claude was the only gate to let a real secret through: a pasted private key, missed in all 3 runs.

Footnote: "Smoke tests, not benchmarks. Labels set by model majority. Costs from metered tokens at list prices, Claude at $2/$10 per million. Qwen cost from an earlier run. † No published serverless price. ‡ EU residency needs self-hosting. All 180 gpt-oss calls ran in eu-north1, read from response host names."

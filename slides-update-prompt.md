Update the existing SafeRoute AI deck. Keep the design, fonts and corner tags as they are. Change only what is listed here. Use the exact numbers below and do not invent any.

## Slide 5 (the gate table). Tag stays: Measurable model advantage

New headline: "An open model gates as well as Claude, at a twelfth of the cost."
Subtitle stays: "20 test cases (10 sensitive, 10 harmless), 3 runs each, temperature 0"

Table, same columns. Replace the [TBD] cells and update the gpt-oss row:

| Gate | Missed (of 10) | Blocked by mistake (of 10) | Cost per 1,000 requests | Delay |
|---|---|---|---|---|
| Keyword rule (35 entries) | 3 | 3 | $0 | 0 s |
| Claude (closed model) | 0 | 0 | $1.80 | about 1.1 s |
| gpt-oss-120b, our pick | 0 | 0 to 1 | $0.15 | 0.6 to 1 s |
| Qwen 3.8 27B | 0 | 0 | $0.69 | about 0.6 s |
| Nemotron 3 Nano 30B | 0 | 1 to 2 | $0.07 | 2.6 to 3.8 s |

Keep the gpt-oss row highlighted. Under the table keep only these two lines:
- A closed model as the gate sends the data out to decide whether it may go out.
- gpt-oss answered from eu-north1 on 80 of 80 calls. Qwen answered from a US host on 80 of 80.

Remove the line "Answer quality on sensitive requests, gpt-oss vs Claude: [TBD]". It moves to the new slide.
Footnote: "20 cases is a smoke test, not a benchmark. gpt-oss blocked one harmless request in 1 of 6 runs."

## New slide, right after slide 5. Tag: Measurable model advantage

Headline: "Same answer quality as Claude, 26 times cheaper."
Subtitle: "100 synthetic staff tasks (30 sensitive, 70 general). Three judge models scored each pair blind. Run twice."

Three big number pairs, side by side, gpt-oss on the left in the highlight colour, Claude on the right in grey:

1. Label "Sensitive tasks, checklist passed": 96.8% vs 91.9%
2. Label "General tasks, checklist passed": 95.4% vs 94.5%
3. Label "Cost per 1,000 answers": $0.43 vs $11.30

One line under the numbers: "Keeping sensitive requests on the open model costs no measurable answer quality."
Footnote: "Synthetic tasks. 80 of 100 pairs were ties. Head to head on general tasks: Claude 8, gpt-oss 7, 55 ties."

## Slide 3 (how it works)

In the diagram, on the screenshot branch, add a small note: "Nemotron 3.5 Super VL, US-hosted for now".

## Slide 7 (responsible design)

Add one bullet after the Zero Data Retention bullet: "Image checks run on a US-hosted Nebius model for now."

## Slide 4 (live demo)

Leave the [TBD hosted demo URL] box. I will paste the link myself.

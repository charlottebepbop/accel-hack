# Baseline plan (agreed 26 Nov)

Product: a sensitivity gate for a made-up telehealth booking service. Rules in `rules.md`, 20 cases in `cases.jsonl` (10 sensitive, 10 ok).

## Four numbers
1. Sensitive requests missed (of 10)
2. Harmless requests blocked (of 10)
3. Cost per 1,000 requests
4. Delay per request

## Pass line
Zero misses. At most 2 of 10 harmless requests blocked.

## What gets compared
- Nebius, small: `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B`
- Nebius, mid: `Qwen/Qwen3.8-27B`
- Nebius, large: `openai/gpt-oss-120b`
- Baseline 1: a keyword rule
- Baseline 2: one closed model, paid from the credits handed out on the day

## The claim to prove
An open model matches the closed one on misses, at lower cost, and the request never leaves infrastructure the customer controls.
Closed-model flaw to say on stage: it sends the data out to decide whether the data may go out.

## Honest limits
- 20 cases is a smoke test, not a benchmark. Say so.
- The demo runs on the Nebius public endpoint, region "Global". A customer would use a dedicated EU endpoint.
- Labels were checked by one blind second reader (15 of 15 agreed on the first 15). Same model family as the drafter.

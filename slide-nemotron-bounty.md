# New last slide: Nemotron bounty

Sources: `~/Documents/accel-hack-alex/report.md` (Phase 2 gate table, Image section), `NEMOTRON_BOUNTY.md`, gate result files recounted 2 Dec 14:10.
Image numbers use the 50-image set, not the 6-document set: the 6-doc set is too small to claim a match with Claude.

---

Add one slide at the end of the existing SafeRoute AI deck, after the current last slide. Keep the design, fonts and corner tag style. Change no other slide. Use the exact numbers and wording below and do not invent any.

Tag: NVIDIA Nemotron bounty

Headline: "Nemotron reads the scans we may not send to Claude."

Subtitle: "Nemotron 3.5 Super VL is our image gate. Sick notes, ID scans, lab results and screenshots arrive as images. gpt-oss cannot read them."

Three number blocks side by side, Nemotron in the highlight colour, Claude in grey underneath each:

1. Label "Text gate, 60 cases": Nemotron "0 missed, 0 wrongly blocked". Under it in grey: "Claude: 1 missed, a pasted private key"
2. Label "Sensitive scans caught, 50 images": Nemotron "35 of 35". Under it in grey: "Claude: 35 of 35"
3. Label "Fields read from scans": Nemotron "84%". Under it in grey: "Claude: 94%"

One line under the blocks: "Its edge is open weights, not vision. We can host it in the EU. Claude we cannot."

Small box at the bottom, title "Next":
- Self-host on NIM in an EU region, with FP8 and guided JSON output.
- LoRA fine-tune for document fields. Data and held-out set ready, not yet run.

Footnote: "Synthetic test sets, smoke tests, not benchmarks. On Token Factory serverless it answered from a US host (us-north1), so image requests do not stay in the EU yet."

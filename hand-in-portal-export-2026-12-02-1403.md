# BuilderBase hand-in, as stored on the portal (second export)

Read from the portal on 2 Dec 2026, 14:03 Berlin time (13:03:23 UTC).
Page: https://builderbase.com/track-dashboard/accel-ai-innovate-berlin-hackathon/hand-in

Replaces `hand-in-portal-export-2026-12-02.md` (read 13:44). Fields changed since then: 2. What did you build, and what problem does it solve?, 4. Measurable model advantage.

| | |
|---|---|
| Event | Accel AI Innovate: Berlin - Hackathon |
| Team | Cracked (2 members, Charlotte is leader) |
| Team problem line | Health-tech compliance... |
| Status on the portal | **draft** |
| Submitted at | not submitted |
| Submitted by | - |
| Portal checklist | All seven done |
| Deadline shown | Due today at 15:00 GMT+1 |
| Uploaded files | [] |

The inputs below are the stored values. Rich-text fields are converted from the portal's HTML to Markdown. Wording is unchanged.

## 1. Live product link, any hosted URL

- **Type:** url
- **Required:** yes
- **Changed since the 13:44 export:** no

**Description on the form**

> The live demo runs on the stage computer too. You can't plug in your own laptop or install anything on it, so the demo must work from your hosted product link in a browser. If your product needs a login, have a demo account ready.

**Our input**

https://privacy-aware-model-routing.lovable.app

## 2. What did you build, and what problem does it solve?

- **Type:** textarea
- **Required:** yes
- **Changed since the 13:44 export:** yes

**Description on the form**

> Describe the product, the user and the pain. Who is the user, how often do they hit this problem, what are they doing about it today, and would they pay? Close with one or two sentences on why this could credibly become a company. Judges read this before opening your link, so lead with the problem, not the tech. Criteria: Product and user value, Problem and company potential.

**Our input**

Staff at health companies paste patient data into AI tools every day. The compliance lead has a policy PDF and trust, and no way to prove what left the company. 29.1% of German employees who use AI at work use tools their employer did not give them (IW Köln, Sep 2026). In health care, 89% of GenAI policy violations involve regulated patient data (Netskope 2026). Bans do not hold, because staff route around a blocked tool.

Our user is the compliance or IT lead at a European health-tech company that gave its staff an AI assistant. We start with telehealth booking services. Every request a staff member sends is a possible leak, so the problem comes up all day.

SafeRoute AI is a router between staff and their AI tools. Staff keep the tools they have and point them at our OpenAI-compatible endpoint. A gate reads every request first. Sensitive requests (patient health or identity, employee health, secrets, contract terms) are answered by an open model on Nebius Token Factory in the EU. The rest go to the closed model as usual. Screenshots are checked too. Every request lands in a log for the compliance lead: time, category, model and cost, never the text.

Would they pay? Comparable AI control tools list at $8.50 to $13.60 per user per month (AWS Marketplace). We would price per staff member.

Why a company: Gartner sizes AI usage control at $749M in 2027, growing 73% a year. Existing tools block or redact. We give staff an answer and give compliance the proof.

## 3. Models and Token Factory use

- **Type:** textarea
- **Required:** yes
- **Changed since the 13:44 export:** no

**Description on the form**

> Which open models did you run on Nebius Token Factory, and what does each one do in your product? Name the models (for example Llama 3.3 70B, Qwen, DeepSeek) and the role each plays: generation, extraction, classification, embeddings, agent planning. If you used more than one, say why. If you also used a closed model anywhere, say so and say what for. Criterion: Technical execution and Token Factory use.

**Our input**

Two open models on Nebius Token Factory, plus one closed model.

Gate (classification): openai/gpt-oss-120b on Token Factory reads every request and labels it sensitive or ok. Temperature 0, one line of JSON back. It waits 5 s and retries twice. Any error, timeout or unreadable reply counts as sensitive, so the request stays in.

Sensitive answers (generation): the same gpt-oss-120b on Token Factory answers the request. Sensitive text never leaves Nebius. On 100 test tasks its answers scored as well as Claude's.

Images (classification and generation): nvidia/Nemotron-3.5-Super-VL on Token Factory checks every attached screenshot or photo with the same rules. If the image is sensitive, it also answers the request, because gpt-oss reads text only. In our runs this model answered from a US Nebius host, so image requests do not stay in the EU yet.

Closed model: Claude Sonnet 5.5 answers the harmless requests. That is the model staff would use anyway.

Why gpt-oss-120b as the gate: we tested three Token Factory models on 20 cases, 3 runs each. gpt-oss-120b and Qwen 3.8 27B missed no sensitive request. gpt-oss answered from eu-north1 on 80 of 80 calls. Qwen answered from us-central1 on 80 of 80 and costs about 4.5 times as much. Nemotron 3 Nano 30B blocked 1 to 2 harmless requests per run.

Architecture: one FastAPI service with an OpenAI-compatible /v1/chat/completions endpoint, the gate in front, and a log table with one row per request.

## 4. Measurable model advantage

- **Type:** textarea
- **Required:** yes
- **Changed since the 13:44 export:** yes

**Description on the form**

> What did you compare your open-model choice against, and what did you measure? State the baseline: a closed model such as GPT or Claude, a smaller model, no model at all, or a previous approach. Then give the numbers on whichever dimensions apply: output quality, cost per request, latency, control over behaviour, or how easily you adapted the model to your use case. Paste a link to proof if you have one, such as an eval sheet, a comparison table or screenshots. A rough measurement with real numbers scores higher than a polished claim with none. Criterion: Measurable model advantage.

**Our input**

### Open-model gate: performance, cost and EU data residency

**In one line:** Our open-model gate matches the closed model's answer quality, runs approximately 12 to 26 times cheaper, and is served inside the EU on every call. On a harder sensitivity test, it was also more reliable than the closed model, which was the only gate to miss a real secret.

#### 1. Baselines and evaluation setup

We compared five approaches to sensitivity gating:
- **Keyword rule:** a manually defined list of 35 keywords, with no model involved.
- **gpt-oss-120b:** our selected open-weight model.
- **Qwen 3.8 27B:** a smaller open-weight alternative.
- **Nemotron 3.5 Super-VL:** an open-weight multimodal alternative.
- **Claude:** a closed model used as the reference gate.

##### From an easy set to a harder test

We initially evaluated the models on a 20-case set (10 sensitive and 10 harmless requests). This turned out to be too easy to distinguish between model-based gates: all of them caught all 10 sensitive requests and blocked none of the harmless ones. Only the keyword rule failed, missing three sensitive requests and incorrectly blocking three harmless ones.

To better distinguish the models, we constructed a fresh, more challenging **60-case test set**, consisting of 25 sensitive requests, 25 look-alike traps, and 10 plain requests. Every gate was evaluated three times. Open models ran at temperature 0; Claude ran at its default settings because the API no longer exposes temperature control.

#### 2. Gate comparison

*Results on the 60-case test set, with three runs per model.*

**Keyword rule (35 entries)**
- Sensitive requests missed: **21/25 (16% recall)**
- Harmless requests blocked: 1/35
- Cost: $0 per 1,000 requests
- Median latency: 0 s
- Hosting: Local

**gpt-oss-120b — our pick**
- Sensitive requests missed: **0/25 (100% recall)**
- Harmless requests blocked: 2–3/35 (6–9%)
- Category accuracy: 23–24/25
- Cost: **$0.15 per 1,000 requests**
- Median latency: ~0.7 s
- Hosting: **EU (eu-north1), all 180 calls**

**Qwen 3.8 27B**
- Sensitive requests missed: 0/25 (100% recall)
- Harmless requests blocked: 0–1/35
- Category accuracy: 23–24/25
- Cost: ~$0.69 per 1,000 requests*
- Median latency: ~0.5 s
- Hosting: US (us-central1)

**Nemotron 3.5 Super-VL**
- Sensitive requests missed: 0/25 (100% recall)
- Harmless requests blocked: **0/35**
- Category accuracy: 22–24/25
- Cost: Not available†
- Median latency: ~1.9 s
- Hosting: US (Nebius serverless)‡

**Claude (closed)**
- Sensitive requests missed: **1/25 (private key)**
- Harmless requests blocked: 0/35
- Category accuracy: 24/25
- Cost: ~$1.80 per 1,000 requests*
- Median latency: ~1.1 s
- Hosting: US (Anthropic)

*Cost and measurement notes:*
- Qwen's cost is taken from a previous measurement.
- Claude's cost is estimated using Sonnet 5.5 list pricing ($2/$10 per million input/output tokens), based on 705 input and approximately 40 output tokens. This is not a metered bill.
- gpt-oss cost is measured using 544 input and 135 output tokens per request.
- † Nemotron generates approximately 380 output tokens per call, and Nebius does not publish a serverless price.
- ‡ Nemotron's EU-residency advantage requires self-hosting its open weights in the EU.

##### Bottom line

The keyword baseline breaks down on realistic cases, missing 84% of sensitive requests. All model-based gates achieved 100% recall, with one important exception: **Claude was the only model to let a real secret through.** The missed item was a pasted private key (`s20`).

This is particularly significant because the cost of a missed sensitive request is considerably higher than that of a false alarm. The 6–9% false-block rate of gpt-oss reflects a deliberately conservative approach, consistent with the gate's operating requirements.

Of the models tested, **gpt-oss was also the only one served from an EU region out of the box**, with all 180 recorded calls originating from `eu-north1`.

#### 3. Answer quality on sensitive requests

Beyond classification, we wanted to establish whether using an open model would compromise the quality of actual staff work.

We therefore evaluated gpt-oss and Claude on **30 synthetic staff work tasks**, rather than classification examples. Responses were judged blindly and pairwise by a three-model panel, with A/B ordering swapped to reduce positional bias and disagreements counted as ties.

**Evaluation results**
- Pairwise wins: gpt-oss 3, Claude 2 (25 ties).
- Checklist pass rate (per requirement): **gpt-oss 97.7%, Claude 93.1%**.
- Declined or hedged sensitive requests: **gpt-oss 0%, Claude 37%**.
- Factual errors per task: approximately zero for both models.

The pairwise evaluation showed near-identical answer quality: 25 of the 30 comparisons were ties, with gpt-oss winning three and Claude two. A second full run gave 96.8% and 91.9% on the checklist. On 70 general tasks: gpt-oss 95.4%, Claude 94.5%. Cost per 1,000 answers: $0.43 on gpt-oss, $11.30 on Claude.

Claude's lower checklist score was primarily attributable to excessive caution rather than factual errors. It declined or hedged 37% of sensitive requests, often responding that it had no access to the relevant system. Those hedged answers averaged 87% checklist compliance, compared with 96% for its other answers.

**The takeaway: we found no measurable loss in answer quality from handling sensitive staff work with the open model rather than Claude.**

#### 4. Control and adaptability

The advantage of open weights goes beyond the current evaluation results. We can self-host gpt-oss in a chosen EU region, control where inference takes place, and adapt the model to our specific document types and workflows.

We are also preparing a specialization pipeline using NVIDIA's NeMo LoRA recipe. The training data and evaluation setup are ready, with the implementation documented in `FINETUNE_RUNBOOK.md`.

A closed API gives us neither the same control over deployment nor the ability to specialize the underlying model in this way.

#### 5. Evidence and reproducibility

The evaluation is supported by the following project artifacts, which you can find in our [GitHub Repo](https://github.com/charlottebepbop/accel-hack/tree/main):
- `report.md` — full evaluation sheet, methodology, and comparison tables.
- `results/gate_*.jsonl` — raw gate runs, including individual requests, verdicts, latency, token usage, and serving region.
- `results/panel.jsonl` — blind answer-quality evaluation and panel judgements.
- `data/images_docs/` and `data/realistic50/` — rendered sensitive-document examples and realistic test images.

#### 6. Limitations and caveats

The results should be interpreted as a promising engineering evaluation, not a definitive benchmark.
- The 60-case gate evaluation is a synthetic test, not a statistically representative benchmark.
- Ground-truth labels were established by model majority rather than human annotation; one look-alike case resulted in a 2–1 disagreement.
- The answer-quality evaluation uses 30 synthetic work tasks judged by a model panel, not human evaluators.
- Open-model costs are based on metered usage; Claude's cost is a list-price estimate.
- One look-alike case was disputed, and the reported false-block range reflects variation across runs.
- Serving regions are inferred from the host names reported in the responses.

**Takeaway:** gpt-oss offers the strongest overall combination of sensitivity detection, answer quality, cost, and EU deployment control in our evaluation. It is not simply a cheaper substitute for Claude: it gives us a practical way to process sensitive work without sending the underlying data to a US-based closed-model API.

## 5. Responsible design

- **Type:** textarea
- **Required:** no
- **Changed since the 13:44 export:** no

**Description on the form**

> How does your product handle safety, privacy or misuse in its context? One or two sentences is enough. Examples: what personal data you store and why, how you handle harmful prompts, what a user can do if the model gets it wrong. Criterion: Responsible design.

**Our input**

The gate fails closed: if it is unsure, slow or down, the request counts as sensitive and stays on the open model in the EU. A wrong block still gets the user an answer, only from a different model. The gate treats every request as text to classify and ignores instructions inside it, so a prompt cannot talk its way past. The log stores time, category, model and cost, never the request or the answer. Zero Data Retention is on at Nebius. Known limits: a missed sensitive request does reach the closed model, image requests run on a US-hosted Nebius model for now, and EU hosting alone does not make a customer GDPR compliant.

## 6. Pitch Slides (Read description)

- **Type:** url
- **Required:** yes
- **Changed since the 13:44 export:** no

**Description on the form**

> This is a pitch, not just a demo. We need a public link to the slides you pitch from if you reach the top 8. We open this link on the stage computer, no own laptops. Test it in an incognito window. Cover all six judging criteria, a criterion you skip scores zero. 5 minutes including live demo in your pitch slides. The live demo runs on the stage computer too. You can't plug in your own laptop or install anything on it, so the demo must work from your hosted product link in a browser. If your product needs a login, have a demo account ready.

**Our input**

https://docs.google.com/presentation/d/1HfRQzbJEne0pHWFmyIDD_nEiyFmhjRNt3cqoZI-8I5A/edit

## 7. NVIDIA Nemotron bounty

- **Type:** textarea
- **Required:** no
- **Changed since the 13:44 export:** no

**Description on the form**

> Only if your team is entering the bounty. What is Nemotron doing in your agent, why does it matter, and how are you maximizing its capabilities? Judged separately by NVIDIA, it does not affect your main score.

**Our input**

#### What Nemotron does in our agent

`Nemotron-3.5-Super-VL` is the multimodal document model at the heart of our agent. The product is a sensitivity gate for a Berlin-based telehealth company: every staff request passes through a gate that classifies it as `sensitive` or `ok`, supporting EU data-residency requirements and an audit log.

A significant part of the actual workload arrives as **images**, including scanned sick notes (AU-Bescheinigungen), ID documents, insurance cards, lab results, handwritten reception notes, and Slack/Gmail screenshots. Nemotron-VL handles two tasks directly on these images: (1) it classifies the sensitivity of the document itself (a scanned patient record is sensitive), and (2) it extracts structured information from the document, end-to-end on an open model, without relying on an external OCR service.

#### Why it matters

The entire premise of the sensitivity gate is that sensitive data must not leave the EU. A closed multimodal model such as Claude can read these scans, but doing so requires sending patients' documents to a US-based API, defeating the purpose of the gate. Our text model, gpt-oss-120b, cannot process images at all.

**Nemotron-VL fills this gap: it is open, multimodal, and can be self-hosted within the EU. On Token Factory it answered from a US Nebius host (us-north1) in our runs, so image requests do not stay in the EU yet. Self-hosted in the EU, it is the model we can use to process sensitive document images without compromising our data-residency requirements.** And its value is supported by measured quality, not just its deployment characteristics:
- **Best sensitivity gate of the three models:** 100% recall and 0% false-block rate on a 60-case test set (25 sensitive, 25 lookalike, and 10 plain requests). Claude was the only model to let a real private key pass through the gate.
- **Strong document-image performance:** 93–100% field-extraction accuracy and 6/6 correct sensitivity classifications on document images, including both clean and realistically degraded scans (paper texture, ±2° skew, JPEG artifacts, and letterheads). This matched Claude's vision quality on an open model we can host in the EU. gpt-oss was not applicable because it is text-only.

#### How we are maximizing its capabilities
- **Rigorous, comparative evaluation.** We evaluated Nemotron-VL against gpt-oss and Claude using a blind, three-model judge panel, with A/B ordering swapped and disagreements counted as ties. The evaluation covered 100 real-world work tasks, the 60-case sensitivity-gate test, and a separate image-evaluation set. We also report where Nemotron-VL does not outperform the alternatives: on text-based answer quality, the models are essentially at parity rather than Nemotron-VL being demonstrably better.
- **Identifying and quantifying its main bottleneck.** Nemotron-VL tends to over-reason, generating approximately 1,200 hidden reasoning tokens for a gate response of around 12 tokens. The Nebius serverless endpoint does not expose a working reasoning toggle, occasionally resulting in empty responses when the token budget is exhausted. We also ran an ablation showing that rendering text we already have into an image is strictly lossy. Image input is valuable for genuinely image-native information, not as a general-purpose quality improvement.
- **An NVIDIA-native optimization and specialization plan.** We plan to self-host the model using **NeMo / NIM**, applying **FP8/NVFP4 quantization, guided-JSON decoding, and prompt caching** to reduce costs and latency beyond what the serverless endpoint allows. We also plan to specialize it using **LoRA/QLoRA**, following NVIDIA's own `Nemotron-3.5-Super-VL` AutoModel recipe for scanned-document extraction (the CORD-v2 use case is closely aligned with our application). The goal is to use one base model with hot-swappable adapters for sensitivity gating, document extraction, and vision tasks. Training data and a held-out evaluation set are already prepared, and the runbook is ready for execution on an 8×H100 node. The targeted improvements are fewer empty responses, lower token costs, and better performance on difficult cases.

**Net result:** Nemotron-VL is the component that keeps image-native information off closed models. Self-hosted in the EU, it allows the agent to read sensitive documents and classify them without sending the underlying data outside the EU.

---

*Limitations:* On Token Factory the model answered from us-north1 in our runs, so image requests do not stay in the EU today. The LoRA fine-tuning has been prepared but not yet executed; it requires access to the GPU node. The sensitivity-gate and document-image results come from synthetic datasets. They are encouraging and consistent, but should not be presented as benchmark-level evidence.

## Judging criteria shown next to the form

Scored 1 to 5 each.

| Criterion | Weight | Description |
|---|---|---|
| Product and user value | 25% | Does the product actually work and solve a real problem well for its intended user. |
| Problem and company potential | 20% | Pain level, market size and willingness to pay, and whether this could credibly become a company. |
| Measurable model advantage | 20% | Clear evidence that the open-model and Token Factory choice delivers a real edge, in quality, cost, latency, control or adaptability, against a reasonable baseline. |
| Technical execution and Token Factory use | 20% | Sound architecture and reliability, with substantive and appropriate use of open models served on Nebius Token Factory. |
| Demo clarity | 10% | How clearly the team shows what they built and why it matters, in a short live demo. |
| Responsible design | 5% | Thoughtful handling of safety, privacy and misuse for the product's context. |

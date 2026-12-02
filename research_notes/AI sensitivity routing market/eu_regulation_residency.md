# EU regulatory and data residency drivers for keeping sensitive AI prompts off US-hosted closed models (state as of 30 Nov 2026)

Research notes. Searched and read 30 Nov 2026. Most sources here are law-firm briefings (secondary) or vendor pages (self-description). Primary law texts are cited where read. Facts marked "not fetched this session" come from statute text the researcher knows but did not re-read today.

## 1. GDPR: US transfers (DPF, Latombe), Art. 9 health data, DPIAs, EDPB Opinion 28/2024

### Takeaway
The EU-US Data Privacy Framework (DPF) is in force and survived its first court challenge (Latombe, General Court, 3 Sep 2025), but an appeal is pending at the Court of Justice (C-703/25 P) with no ruling found as of late Nov 2026. So US transfers are lawful today but carry a "Schrems III" tail risk. That risk, plus Art. 9 health data and DPIA duties, is the main GDPR driver for EU-only routing.

### Cited Findings
- General Court dismissed Latombe's annulment action against the DPF adequacy decision on 3 Sep 2025, ruling on the merits. — [Hunton](https://www.hunton.com/privacy-and-cybersecurity-law-blog/eus-general-court-confirms-adequacy-of-eu-u-s-data-privacy-framework); [IAPP](https://iapp.org/news/a/european-general-court-dismisses-latombe-challenge-upholds-eu-us-data-privacy-framework)
- Latombe appealed on 31 Oct 2025, case C-703/25 P. Grounds include the appointment and dismissal rules for judges of the US Data Protection Review Court. Appeal notice published in the OJ. — [EUR-Lex C/2025/6610](https://eur-lex.europa.eu/eli/C/2025/6610/oj/eng); [WilmerHale, 1 Dec 2025 (secondary)](https://www.wilmerhale.com/en/insights/blogs/wilmerhale-privacy-and-cybersecurity-law-blog/20251201-european-court-of-justice-to-review-challenge-to-eu-us-data-privacy-framework); [heise](https://heise.de/-10965203)
- Baker McKenzie: the DPF "remains in force"; businesses should keep applying GDPR Chapter V. — [Baker McKenzie (secondary)](https://connectontech.bakermckenzie.com/eu-us-data-privacy-framework-still-business-as-usual/)
- Background: the CJEU struck down the previous Privacy Shield in Schrems II (C-311/18, July 2020), which is why practitioners treat each US framework as reversible. — [EUR-Lex C-311/18](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:62018CJ0311) (not fetched this session)
- EDPB Opinion 28/2024 (adopted 17 Dec 2024): whether an AI model is anonymous is a case-by-case test with a high bar; legitimate interest can be a legal basis for developing and deploying AI models if the three-step test passes; unlawful processing during development can affect the lawfulness of later deployment, and DPAs can order corrective measures. — [EDPB Opinion PDF](https://edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf); [EDPB press release](https://www.edpb.europa.eu/node/8396_en); [IAPP summary](https://iapp.org/news/a/edpb-weighs-in-on-key-questions-on-personal-data-in-ai-models); [Ropes & Gray (secondary)](https://www.ropesgray.com/en/insights/viewpoints/102jsen/ifs-bots-and-maybes-assessing-the-edpbs-opinion-on-ai-models)
- Pending GDPR changes (Digital Omnibus, COM(2025) 837): the Commission proposed a new Art. 9 route for special-category data incidentally present in AI training/testing data. The Council position narrows it to "incidental and residual" data, drops the explicit legitimate-interest amendment, and adds a recital that developing or running an AI system is not in itself a legitimate interest. Still in negotiation; no Parliament position on the GDPR part found. **Proposed, not in force.** — [Addleshaw Goddard (secondary)](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/data-protection/eu-digital-omnibus-european-council-adopts-its-position/); [EDRi (advocacy)](https://edri.org/?p=63792); [Latham & Watkins on the proposal](https://www.lw.com/en/insights/digital-omnibus-eu-commission-proposes-to-streamline-gdpr-and-eu-ai-act)
- German DSK guidance: "KI und Datenschutz" orientation guide (May 2024, LLM focus), a TOMs guide for AI systems (2025), and an RAG-specific guide v1.0 (Nov 2025) that says "significant risks remain". — [DSK OH KI (via BayLDA)](https://www.datenschutz-bayern.de/dsbk-ent/DSK_OH_KI_und_Datenschutz.pdf); [DSK OH RAG 2025](https://www.datenschutz-berlin.de/fileadmin/user_upload/pdf/publikationen/DSK/orientierungshilfen/2025-DSK-OH_RAG.pdf); [Tagesspiegel Background](https://background.tagesspiegel.de/digitalisierung-und-ki/monitoring/datenschutzkonferenz-veroeffentlicht-orientierungshilfe-zu-ki-systemen-mit-retrieval-augmented-generation-rag)
- LfDI Mecklenburg-Vorpommern published an AI guide in July 2026 that includes a chapter on AI agents. — [LfDI MV, 07/2026](https://www.datenschutz-mv.de/static/DS/Dateien/Publikationen/Broschueren/KI_Leitfaden_LfDI%20MV_07_2026.pdf)

### Inferences
- Health data is Art. 9 data. Processing it needs an Art. 9(2) exception, and large-scale health processing with new technology is a standard DPIA trigger under Art. 35 ([GDPR on EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj), not fetched this session). Sending it to a US LLM adds a Chapter V transfer on top. EU-only processing removes the transfer layer but not the Art. 9 basis or the DPIA.
- A DPF-certified US vendor is a lawful route today. The compliance lead's worry is reversibility: if C-703/25 P goes against the DPF, every US-routed prompt flow needs SCCs plus a transfer impact assessment overnight. Routing sensitive prompts to EU infra is a hedge against that event, not a current legal requirement.
- Opinion 28/2024 gives deployers a duty to check how a model was trained. That applies equally to open-weight models. Running Llama or gpt-oss in the EU does not answer "was it trained lawfully".

### Gaps
- No date found for a CJEU hearing, AG opinion or judgment in C-703/25 P. Check the CJEU case register.
- No EDPB or DSK text found that says, specifically, that prompts with health data must not go to US LLMs. The driver is inferred from general rules, not a named prohibition.
- European Parliament's position on the GDPR part of the Digital Omnibus not found.

## 2. US CLOUD Act and EU residency offers from OpenAI, Anthropic, Microsoft, Google

### Takeaway
All four US vendors now sell EU storage and some EU inference, but the offers differ in scope, and none removes CLOUD Act reach, because that follows corporate control, not server location. Microsoft France said so under oath in the French Senate (June/July 2025).

### Cited Findings
- **CLOUD Act admission:** Microsoft France's legal director, asked under oath in the French Senate whether French citizens' data could be kept from US authorities without French approval, answered "No, I cannot guarantee it." — [The Register, 25 Jul 2025](https://www.theregister.com/2025/07/25/microsoft_admits_it_cannot_guarantee/); [heise](https://heise.de/-10494789). Microsoft declined comment to The Register. Several follow-on pieces come from competitors (Nextcloud) with a commercial interest.
- Commentary holds that the CLOUD Act binds by corporate nationality/control, so an EU region run by a US company does not remove exposure. A vendor blog argues a French parent (Mistral AI SAS) cannot be ordered directly; that claim is low-authority and depends on whether a US subsidiary controls the data. — [the-decoder (secondary)](https://the-decoder.com/mistral-now-offers-eu-data-processing-and-priority-access-but-both-come-with-important-limits/); [sota.io (vendor blog, low authority)](https://sota.io/blog/mistral-ai-eu-native-llm-api-gdpr-no-cloud-act-2026)
- **OpenAI, ChatGPT Enterprise/Edu:** Europe (EEA + Switzerland) storage at rest, including backups. Inference residency (GPU execution in region) requires EU data residency. Not covered: "all CPU-based processing or ... system data more broadly", e.g. PDF text extraction, routing, auth, analytics, workspace metadata, billing, logins; third-party GPTs and non-GA features ineligible. Applies to new conversations only. No extra cost on Enterprise/Edu. — [OpenAI Help Center, read 30 Nov 2026](https://help.openai.com/en/articles/9903489-european-data-residency)
- OpenAI added in-region GPU inference for eligible ChatGPT Enterprise, Edu and ChatGPT for Healthcare in Jan 2026 (per search summary of OpenAI update; not read in full). — [OpenAI blog](https://openai.com/index/introducing-data-residency-in-europe/)
- **OpenAI API:** Europe residency set per new Project; requests "handled in-region ... with zero data retention"; only some endpoints and models supported. — [OpenAI announcement, Feb 2025](https://openai.com/index/introducing-data-residency-in-europe/); [OpenAI API docs](https://developers.openai.com/de-DE/api/docs/guides/data-residency); [TechCrunch](https://techcrunch.com/2025/02/06/openai-launches-data-residency-in-europe)
- **Anthropic:** Its regional-compliance page (read 30 Nov 2026) lists Europe as "Included" on AWS Bedrock and GCP Vertex and "Coming soon" on Microsoft Foundry. It lists no first-party (claude.ai / Claude API) EU option. It defines data residency (where prompts, outputs, history are stored) separately from inference residency (where requests are processed), and warns that global endpoints can route to any region. — [claude.com/regional-compliance](https://claude.com/regional-compliance)
- Third-party write-ups (Aug to Sep 2026) say direct Anthropic API and claude.ai still lack EU-only processing; EU residency comes via Bedrock eu-central-1 or Vertex EU regions. — [sonomos.ai (vendor blog, secondary)](https://sonomos.ai/blog/claude-eu-data-residency-2026/); [Heuking, 6 May 2026 (law firm)](https://www.heuking.de/en/news-events/newsletter-articles/detail/anthropic-claude-in-the-enterprise-data-protection-and-compliance-requirements-for-the-use-of-generative-ai.html); Bedrock fallback-region risk: [Requesty blog](https://www.requesty.ai/blog/claude-eu-data-residency-bedrock-quota-fallback-regions)
- **Azure OpenAI (Microsoft Foundry):** "Data Zone" deployments keep processing in EU Data Boundary regions (as of May 2026: France, Germany, Italy, Netherlands, Norway, Poland, Spain, Sweden, Switzerland). Data at rest stays in the resource's chosen region. "Global" deployments can process anywhere. — [Microsoft Learn, deployment types](https://learn.microsoft.com/azure/foundry/foundry-models/concepts/deployment-types); [Azure blog on Data Zones](https://azure.microsoft.com/en-us/blog/enterprise-trust-in-azure-openai-service-strengthened-with-data-zones)
- Microsoft's EU Data Boundary change log reportedly has an 9 Oct 2026 entry removing OpenAI from services that transfer some data out of the boundary. Not verified in full. — [Microsoft EUDB change log](https://learn.microsoft.com/privacy/eudb/change-log)
- Microsoft also lists optional capabilities that move customer or pseudonymised data out of the EU Data Boundary. — [Microsoft Learn, EUDB optional transfers](https://learn.microsoft.com/et-ee/privacy/eudb/eu-data-boundary-transfers-for-optional-capabilities)

### Inferences
- "EU data residency" in vendor marketing usually means storage at rest. Inference residency is a separate, narrower promise, and CPU-side processing, metadata, logs and abuse monitoring often sit outside it. A compliance lead has to read the exclusions list, not the headline.
- For care data in Germany, US-vendor EU regions can satisfy GDPR location wishes and § 393 SGB V location rules (see section 4) but cannot answer the CLOUD Act question. That gap is the main argument EU-owned providers make.

### Gaps
- Google Gemini (Workspace and Vertex AI) EU residency and ML processing terms were not researched in this session.
- Anthropic first-party EU endpoint: a Feb 2026 post mentioned a waitlist and Q2 2026 rollout; not confirmed by any Anthropic primary source found. Treat as unconfirmed.
- Abuse-monitoring retention (e.g. 30-day logs) per vendor not checked.

## 3. EU AI Act obligations for deployers of general-purpose AI (timeline as of late 2026)

### Takeaway
The AI Omnibus (Regulation (EU) 2026/1744) is in force since 27 Jul 2026. It delays high-risk rules to 2 Dec 2027 (Annex III) and 2 Aug 2028 (Annex I) and softens Art. 4 AI literacy. For a company using ChatGPT/Claude internally, the AI Act puts little on the deployer today. It is not a strong driver for EU-only hosting; GDPR and sector law are.

### Cited Findings
- AI Omnibus: provisional deal 7 May 2026; Council final approval 29 Jun 2026; signed 8 Jul 2026; published in OJ 24 Jul 2026; in force 27 Jul 2026 as Regulation (EU) 2026/1744. — [Cuatrecasas](https://www.cuatrecasas.com/en/portugal/intellectual-property/art/digital-omnibus-ai-has-been-published); [White & Case](https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act); [EEAS/Council press](https://eeas.europa.eu/delegations/chile/artificial-intelligence-council-gives-final-green-light-simplify-and-streamline-rules_en)
- New dates: Annex III high-risk from 2 Dec 2027 (was 2 Aug 2026); Annex I from 2 Aug 2028; public-authority AI systems until 2 Aug 2030; Art. 50(2) marking duties for gen-AI systems already on market by 2 Aug 2026 apply from 2 Dec 2026; new bans on non-consensual intimate imagery and CSAM from 2 Dec 2026. Special-category data may be processed for bias detection under "strict necessity". New "small mid-cap" relief (<750 staff). — [Orrick, Jul 2026 (secondary)](https://www.orrick.com/ja-JP/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes); [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/); [Hogan Lovells](https://www.hoganlovells.com/en/publications/eu-legislators-agree-to-delay-for-highrisk-ai-rules)
- The Omnibus "softens the AI literacy obligation under Article 4". — [search summary of Cuatrecasas/White & Case](https://www.cuatrecasas.com/en/global/intellectual-property/art/council-eu-approves-digital-omnibus-ai). Exact new wording not read (White & Case page returned 403; Orrick did not cover it).
- Original AI Act timeline: Art. 4 AI literacy and Art. 5 bans applied from 2 Feb 2025; GPAI provider obligations from 2 Aug 2025. — [AI Act, Art. 113, EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/oj) (not fetched this session)

### Inferences
- GPAI obligations (Art. 53/55) sit on model providers (OpenAI, Anthropic, Mistral, Meta, OpenAI for gpt-oss), not on a company that only uses the model. A company that fine-tunes or wraps an open-weight model and offers it under its own name may become a provider; worth flagging for anyone self-hosting.
- Care documentation and internal ops prompting are generally not Annex III high-risk uses. Triage or eligibility decisions about patients or benefits could be. The delay to Dec 2027 means none of that bites in 2026.

### Gaps
- Exact new text of Art. 4 after Regulation 2026/1744 (whether the duty moved from providers/deployers to the Commission and Member States, as the Nov 2025 proposal suggested) was not confirmed from a read source.

## 4. Health care: EHDS, § 203 StGB, § 393 SGB V / BSI C5, guidance on generative AI

### Takeaway
In Germany, § 393 SGB V is the hardest rule: cloud processing of health/social data by statutory care providers and their processors needs a current C5 Type 2 attestation, processing in Germany, the EU or an adequacy country, and a German establishment of the processor. § 203 StGB adds criminal liability for disclosing patient secrets, which pushes toward providers bound by confidentiality. EHDS mostly applies from 2027 onward and is not a direct LLM-hosting rule.

### Cited Findings
- **§ 393 SGB V:** applies to healthcare providers, statutory health and long-term care insurers ("Kranken- und Pflegekassen") and their processors. Processing allowed "im Inland", in an EU member state, an equated state, or a third country with an Art. 45 GDPR adequacy decision, "sofern die datenverarbeitende Stelle über eine Niederlassung im Inland verfügt". Requires a current C5 attestation on the C5 basic criteria, and the customer criteria from the audit report must be implemented. From 1 Jul 2025 only a C5 Type 2 counts (new systems: Type 1 for first 18 months). — [gesetze-im-internet.de § 393 SGB V, read 30 Nov 2026](https://www.gesetze-im-internet.de/sgb_5/__393.html)
- § 393 does not apply outside statutory insurance (e.g. private insurers, self-pay care) and carries no fines under SGB V; contractual claims remain. — [SRD Rechtsanwälte (secondary)](https://www.srd-rechtsanwaelte.de/blog/cloud-nutzung-im-gesundheitswesen-393-sgb-v-und-c5-testat)
- A draft BMG regulation sets when equivalent certificates count instead of C5; a 2026 Rödl article says a new attestation standard becomes mandatory for § 393 from June 2027. Dates differ between sources. — [BMG C5-Äquivalenz-VO draft](https://www.bundesgesundheitsministerium.de/fileadmin/Dateien/3_Downloads/Gesetze_und_Verordnungen/GuV/C/C5-AequivalenzVO_RefE.pdf); [Rödl, 29 May 2026](https://www.roedl.com/insights/c5-pflicht-neues-c3a-framework/); [DKG statement](https://www.dkgev.de/fileadmin/default/Mediapool/1_DKG/1.3_Politik/Stellungnahmen/2025-01-24_DKG-Stellungnahme_RefE_C5-AEquivalenz-Verordnung.pdf)
- **§ 203 StGB:** criminalises unauthorised disclosure of secrets by doctors, care staff and other professionals. Since the 2017 reform, disclosure to "sonstige mitwirkende Personen" (service providers) is allowed if needed for their work, and the professional must bind them to confidentiality. — [§ 203 StGB](https://www.gesetze-im-internet.de/stgb/__203.html) (not fetched this session; no source found applying it to LLM services specifically)
- **EHDS (Regulation (EU) 2025/327):** published 5 Mar 2025; general application 26 Mar 2027, with later milestones 2029, 2031, 2035. — [EUR-Lex 2025/327](https://eur-lex.europa.eu/eli/reg/2025/327/oj/eng); [European Commission EHDS page](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en); [Kennedys (secondary)](https://www.kennedyslaw.com/en/thought-leadership/article/2026/the-european-health-data-space-is-in-force-implications-for-healthcare-medtech-and-life-sciences)

### Inferences
- A US vendor's EU region can meet the § 393 location clause (EU processing) if it has a German establishment and a C5 Type 2 covering the AI service. AWS, Microsoft and Google publish C5 attestations for many services; whether a given LLM service is in C5 scope must be checked per service. Not verified here.
- Open-weight on an EU provider helps § 393 only if that provider holds a C5 Type 2 and a German establishment. A Finnish or French GPU host without C5 fails § 393 just as a US one would.
- § 203 risk is about who sees the secret. Zero data retention, no human review and a confidentiality contract reduce it. Provider nationality matters only indirectly, via CLOUD Act compelled access.

### Gaps
- KHZG (Krankenhauszukunftsgesetz) is a funding programme; no AI-hosting rule found in it this session.
- No German national or Länder guidance found specific to generative AI in hospitals or care homes. Not found ≠ does not exist.
- No court ruling or DPA statement found on § 203 StGB and LLM prompts.

## 5. Sector rules that push on-prem or EU-only processing (DORA, public sector)

### Takeaway
DORA (in force since Jan 2025) governs ICT third-party risk for financial entities and, since Nov 2025, puts 19 designated critical ICT providers under direct EU oversight. It does not mandate EU-only processing, but exit plans, concentration risk and subcontractor chains make US LLM APIs harder to approve. Public-sector rules (German federal AI guidelines) lean toward sovereign hosting.

### Cited Findings
- The ESAs designated the first 19 critical ICT third-party providers (CTPPs) under DORA on 18 Nov 2025, including hyperscale cloud providers, data centre providers and financial-sector tech providers; list updated yearly. — [ESMA press release](https://www.esma.europa.eu/press-news/esma-news/european-supervisory-authorities-designate-critical-ict-third-party-providers); [EIOPA](https://eiopa.europa.eu/european-supervisory-authorities-designate-critical-ict-third-party-providers-under-digital-2025-11-18_en); [HSF Kramer (secondary)](https://www.hsfkramer.com/ko/notes/tmt/2025-posts/european-supervisory-authorities-reveal-first-ctpps-under-dora)
- German federal administration has AI guidelines (BMDS). — [BMDS Leitlinien KI Bundesverwaltung](https://bmds.bund.de/fileadmin/BMDS/Dokumente/CDR_Leitlinien-ki-bundesverwaltung.pdf) (not read in full)
- BaFin-linked orientation on ICT risks of AI exists (hosted copy). — [Reed Smith copy](https://www.reedsmith.com/media/wolbjgu1/dl_anlage_orientierungshilfe_ikt_risiken_bei_ki.pdf) (not read)

### Inferences
- For banks, the pressure is operational resilience and exit strategy, not data location. An open-weight model is substitutable across hosts, which helps the DORA exit-plan argument more than residency does.

### Gaps
- Named CTPP list not read (whether Microsoft, Google, AWS, or any LLM vendor is on it).
- No public-sector rule found that legally bans US LLMs; French "SecNumCloud" and Germany's sovereign cloud requirements not researched this session.

## 6. Does an open-weight model on an EU provider meet these needs better?

### Takeaway
Partly. An EU-owned host running an open-weight model in EU data centres removes the GDPR transfer question and most of the CLOUD Act argument. It does not by itself satisfy Art. 9, DPIA, § 393 C5 or § 203 duties, and defaults matter: Nebius keeps inputs unless Zero Data Retention is switched on, and some of its models run in the US.

### Cited Findings
- **Nebius AI Studio:** keeps inputs/outputs for speculative decoding unless the user enables "Zero Data Retention" in the account profile; enabling it "may impact the level of service". Says it does not train on customer data. Processing location "depends on the specific AI model you choose"; EU data centres in Finland and France, plus US data centres. — [Nebius AI Studio legal quick guide](https://docs.studio.nebius.com/legal/legal-quick-guide); [Nebius AI Studio privacy policy](https://docs.studio.nebius.com/legal/privacy-policy)
- Nebius sites: Mäntsälä (Finland), Equinix PA10 colocation in Paris (Saint-Denis), planned 310 MW site in Lappeenranta (Finland). — [Nebius Paris launch](https://nebius.com/blog/posts/nebius-launches-gpu-cluster-in-paris-france); [Nebius Finland 310 MW](https://nebius.com/newsroom/nebius-to-construct-310-mw-ai-factory-in-finland); [DCD](https://www.datacenterdynamics.com/en/news/nebius-deploys-ai-cluster-at-equinix-data-center-in-paris/)
- **Mistral:** La Plateforme hosts data in the EU by default; US hosting only via the US endpoint. A June 2026 overview flags Google Cloud as a subprocessor and US processing for some routes, so CLOUD Act risk should still be assessed. Mistral Compute lists a Sweden site (EcoDataCenter) under build; first external Compute customers onboarded March 2026. Microsoft distributes Mistral models via Foundry. — [Waimakers GDPR overview (secondary)](https://www.waimakers.com/en/resources/gdpr-compliance/mistral-ai); [Mistral AI Cloud page](https://mistral.ai/products/ai-cloud/); [Mistral regional inference news](https://mistral.ai/fr/news/regional-inference-open-models-new-compute/); [Cybernews](https://cybernews.com/ai-news/microsoft-mistral-partnership/)
- Anthropic's own page notes "global endpoints" can route to any region; the same applies to any multi-region host, EU or not. — [claude.com/regional-compliance](https://claude.com/regional-compliance)

### Inferences
- Five checks matter more than the provider's passport:
  1. Where the GPUs that serve this model sit (per model, not per company).
  2. Whether zero retention is the default or must be switched on, and what logs remain.
  3. Who controls the legal entity. A Dutch-HQ company with US listing or US offices, or an EU company using a US subprocessor, may still face US legal process. Nebius is Amsterdam-HQ and Nasdaq-listed (general knowledge, not verified here).
  4. Certifications the sector needs (C5 Type 2 for § 393; ISO 27001; SecNumCloud in France).
  5. Subprocessors (e.g. Mistral on Google Cloud).
- What open-weight adds that US-vendor EU regions cannot: the option to move the same model to another EU host or on-prem. That answers DORA exit planning and future DPF failure better than residency alone.
- What it does not add: lawful training provenance (EDPB 28/2024 applies to open models too), Art. 9 legal basis, DPIA, § 203 confidentiality contract.
- Quality trade-off is out of scope here but is the main reason companies still route some work to US closed models.

### Gaps
- STACKIT, IONOS, OVHcloud, Scaleway LLM services (C5 status, ZDR defaults, GPU locations) were not researched in this session.
- Nebius's C5 status and German establishment not checked; needed to judge § 393 fit for German care providers.
- Mistral's own DPA and subprocessor list not read (only secondary summaries).

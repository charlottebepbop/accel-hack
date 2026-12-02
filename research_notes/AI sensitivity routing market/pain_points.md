# Pain points of compliance, security and IT leads with employee GenAI use (Europe, regulated sectors, health care), as of late 2026

Researched 30 Nov 2026. About 20 searches and fetches. Most figures were read from press releases or secondary coverage, not from the full PDFs. Each one is marked: **[IND]** = independent (association, research institute, academic, regulator); **[VEN]** = paid for by a vendor that sells a product against the problem; **[VEN-adj]** = vendor or consultancy that does not sell DLP or AI-security (e.g. Microsoft, KPMG, IBM). The IBM breach study is run by Ponemon Institute and paid for by IBM, which sells security products.

## 1. How many employees paste sensitive data into AI tools, and how much is shadow AI (personal accounts)?

### Takeaway
Independent German data puts shadow AI at about 3 in 10 AI-using employees (IW, 2026). About 4 in 10 German firms assume it happens (Bitkom, 2025). Vendor telemetry says 2.6% to 40% of prompts or data flows carry sensitive data, depending on how "sensitive" is defined. Customer data, source code and credentials lead. In health care, regulated patient data is the largest category by far: 89% of GenAI policy violations (Netskope, vendor).

### Cited Findings

**Independent, Europe / Germany**
- [IND] IW Köln (Institut der deutschen Wirtschaft), Kurzbericht Nr. 63, published 19 Sep 2026. Representative IW employee survey, almost 5,000 employees, fieldwork Mar to Apr 2026. Subsample: 2,793 employed AI users. **29.1% of employees who use AI at work use tools their employer did not provide.** Under-30s: 38.4%. Over-55s: 20.7%. Firms under 50 staff: 33.5%. Firms with 250+ staff: 25.5%. No sector breakdown. — [IW Köln](https://www.iwkoeln.de/studien/barbara-engels-andrea-hammermann-schatten-ki-beschaeftigte-sind-schneller-als-ihre-betriebe.html)
- [IND] IW finding: shadow AI is *higher*, not lower, where employers actively support AI skills (44.5% vs 21.3%). With controls, strong employer support goes with +19.9 percentage points shadow-AI likelihood. Authors read it as tools lagging behind demand. Cross-sectional, so correlation only. — [IW Köln](https://www.iwkoeln.de/studien/barbara-engels-andrea-hammermann-schatten-ki-beschaeftigte-sind-schneller-als-ihre-betriebe.html)
- [IND] Bitkom (German digital industry association), Bitkom Research. Representative survey of 604 companies in Germany with 20+ staff, calendar weeks 27 to 32 of 2025. Private AI tools are widespread in 8% of firms (2024: 4%) and occur in single cases in 17% (2024: 13%). Another 17% suspect it but don't know. So about 4 in 10 firms assume private AI use. Firms that provide official AI access: 23% (20 to 99 staff), 36% (100 to 499), 43% (500+). — [Bitkom press release](https://www.bitkom.org/Presse/Presseinformation/Beschaeftigte-nutzen-vermehrt-Schatten-KI); [it-daily summary](https://www.it-daily.net/shortnews/schatten-ki-bitkom)
- [IND] ISACA (professional association), Europe AI pulse poll. 561 business and IT professionals in Europe, 28 Mar to 14 Apr 2025. 83% believe employees in their organisation use AI. Only 31% have a formal, comprehensive AI policy. — [ISACA](https://www.isaca.org/about-us/newsroom/press-releases/2025/ai-use-is-outpacing-policy-and-governance-isaca-finds)
- [IND] ISACA Europe 2026 follow-up. 681 digital trust professionals in Europe, 6 to 22 Feb 2026. 42% have a formal, comprehensive AI policy. — [ISACA 2026](https://www.isaca.org/about-us/newsroom/press-releases/2026/a-third-of-european-organisations-dont-know-if-they-have-been-hit-by-an-ai-powered-cyberattack) (figure from search summary; page not fetched)

**Independent / academic-led, global**
- [IND/VEN-adj] University of Melbourne with KPMG, "Trust, Attitudes and Use of AI: A Global Study 2025". 48,000+ people, 47 countries, Nov 2024 to Jan 2025. KPMG co-funded and co-published it. **48% of employees admit using AI in ways that break company policy.** The press release gives "uploading sensitive company information into free public AI tools like ChatGPT" as an example, but no separate percentage for uploads. 57% hide their AI use and present AI output as their own. — [KPMG](https://kpmg.com/au/en/insights/artificial-intelligence-ai/trust-in-ai-global-insights-2025.html); [Univ. Melbourne](https://fbe.unimelb.edu.au/newsroom/media-release-global-study-reveals-trust-of-ai-remains-a-critical-challenge-reflecting-tension-between-benefits-and-risks)
- [IND, analyst] Gartner. Survey of 302 cybersecurity leaders, Mar to May 2025, published 19 Nov 2025. **69% of organisations suspect or have evidence that employees use prohibited public GenAI.** Gartner predicts more than 40% of enterprises will have a security or compliance incident from unauthorised shadow AI by 2030 (prediction, not data). — [Gartner press release](https://www.gartner.com/en/newsroom/press-releases/2025-11-19-gartner-identifies-critical-genai-blind-spots-that-cios-must-urgently-address0)

**Vendor-adjacent surveys (2024 data, older)**
- [VEN-adj] Microsoft and LinkedIn, 2024 Work Trend Index. 31,000 knowledge workers in 31 countries, published 8 May 2024. **78% of AI users bring their own AI tools to work (BYOAI).** That is 78% of AI users, not of all workers. More than half of AI users don't want to admit using it at work. Microsoft sells Copilot as the sanctioned alternative. — [Microsoft](https://news.microsoft.com/source/2024/05/08/microsoft-and-linkedin-release-the-2024-work-trend-index-on-the-state-of-ai-at-work/)
- [VEN] Software AG. 6,000 knowledge workers (US, UK, Germany, 2,000 each), Sep 2024, published Nov 2024. About 50% of all respondents bring their own AI tools. Reasons: independence 53%, IT doesn't offer what they need 33%. — [eWeek](https://www.eweek.com/news/unauthorized-ai-use-surges-at-work/); [Unleash](https://www.unleash.ai/artificial-intelligence/half-of-workers-use-unauthorized-ai-at-work-and-dont-want-to-quit-software-ag/)

**Vendor telemetry (what gets pasted). All [VEN], all sell DLP or AI-security products.**
- [VEN] Harmonic Security, full-year 2025 analysis, published Jan 2026. 22.4 million prompts. **2.6% (579,000) contained company-sensitive data.** ChatGPT was 71.2% of exposures. — [search summary of Harmonic coverage](https://harmonic.security/resources/genai-data-exposure-report-fa6wt) (primary page not fetched)
- [VEN] Harmonic Security, Q2 2025 (published 31 Jul 2025). About 1 million prompts and 20,000 files sent to about 300 GenAI tools. **4.37% of prompts and about 22% of uploaded files contained sensitive content**: source code, credentials, M&A documents, customer or employee records, financials. 26.3% of sensitive prompts went to the free version of ChatGPT. — [Help Net Security](https://www.helpnetsecurity.com/2025/08/05/genai-sensitive-data-exposure/); [Axios](https://www.axios.com/2025/07/31/workers-company-secrets-chatgpt). Coverage disagrees on the exact time window.
- [VEN] Harmonic Security, Q4 2024 (published Jan 2025). Tens of thousands of prompts. 8.5% of prompts put sensitive data at risk. Of those, 45.8% customer data, plus employee data, legal/finance, security data, code. — [Campus Technology](https://campustechnology.com/Articles/2025/01/22/Study-1-in-10-AI-Prompts-Could-Expose-Sensitive-Data.aspx?p=1)
- [VEN] LayerX, Enterprise AI and SaaS Data Security Report 2025 (Oct 2025). Browser-extension telemetry from enterprise customers, so it sees web use only, not API. **77% of users paste data into GenAI tools. 82% of that pasting comes from unmanaged (personal) accounts. 22% of pastes include PII or payment card data. 67% of AI use runs through unmanaged personal accounts.** Copy/paste, not file upload, is the main leak path. — [The Hacker News](https://thehackernews.com/2025/10/new-research-ai-is-already-1-data.html); [The Register](https://theregister.com/2025/10/07/gen_ai_shadow_it_secrets); [report PDF](https://go.layerxsecurity.com/hubfs/LayerX_Enterprise_AI_and_SaaS_Data_Security_Report.pdf). TechRepublic gives 71.6% for non-corporate access instead of 67%.
- [VEN] Cyberhaven, AI Adoption & Risk Report 2025 (Apr 2025). Telemetry from customer data flows. **34.8% of corporate data employees put into AI tools is sensitive** (27.4% a year earlier, 10.7% two years earlier). Top categories: source code 18.7%, R&D 17.1%, sales and marketing 10.7%. — [Cyberhaven press release](https://cyberhaven.com/press-releases/cyberhaven-report-majority-of-corporate-ai-tools-present-critical-data-security-risks). The 2026 edition reports 39.7% of AI interactions involve sensitive data, and an employee puts sensitive data in about once every 3 days. — [Cyberhaven 2026](https://www.cyberhaven.com/press-releases/cyberhaven-2026-ai-adoption-risk-report). Coverage of the 2025 figures is inconsistent across outlets.

**Health care (vendor telemetry, global, no Europe split)**
- [VEN] Netskope Threat Labs, Healthcare 2026 report, published 2 Mar 2026. Data: anonymised usage from a subset of Netskope health care customers, 1 Dec 2024 to 31 Dec 2025. **Regulated health data = 89% of GenAI data policy violations in health care (31% across all industries).** Source code 5%, IP 5%. Share of organisations with personal GenAI account use fell from 82% to 32%. Organisation-managed GenAI rose from 12% to 56%. Users switching between personal and enterprise accounts rose from 5% to 10%. Top apps by share of orgs: ChatGPT 68%, Copilot 63%, Gemini 57%, NotebookLM 30%. In personal cloud apps, regulated data was 82% of violations. — [Netskope Healthcare 2026](https://threatlabs.netskope.com/reports/2026/threat-labs-report-healthcare-2026). **Conflict:** secondary coverage of the same report says "43% of healthcare workers still use personal GenAI accounts" and managed use "rose from 18% to 67%". — [SecurityBrief](https://securitybrief.co.uk/story/genai-use-in-healthcare-sparks-rise-in-sensitive-data-violations). The fetched Netskope page gives 82% to 32% and 12% to 56%. Use the Netskope page figures, or check the PDF.
- [VEN] Netskope Healthcare 2025 (May 2025, 12 months prior). 81% of all data policy violations in health care involved regulated health data, mostly uploads to personal cloud storage. 88% of health care orgs use GenAI. In GenAI-related violations: regulated data 44%, source code 29%, IP 25%, passwords/keys 2%. — [Help Net Security](https://www.helpnetsecurity.com/2025/05/08/healthcare-workers-upload-sensitive-data-genai)

### Inferences
- The two best independent German numbers measure different things. IW (29.1%) counts *employees* among AI users. Bitkom (about 40%) counts *firms* that suspect use. Neither measures what data goes in.
- Telemetry rates vary 10x (2.6% to 40%) because definitions differ: per prompt vs per data volume, keyword vs classifier, and "sensitive" incl. or excl. code. Quote the definition with the number.
- Health care is the extreme case on data type: nearly all GenAI violations there are regulated patient data, versus about a third elsewhere. That is the strongest data point for a sensitivity-routing pitch in health care.
- Netskope's health care trend (personal accounts falling, managed rising) suggests sanctioned tools reduce personal-account use. It also shows that, as of end 2025, a third of health care orgs still had personal-account use.

### Gaps
- No independent survey found that measures the share of European employees who put *health, HR or credential* data into AI tools. Only vendor telemetry covers data types.
- No ENISA publication with survey numbers on employee GenAI use was found in this pass (not searched in depth).
- Microsoft Work Trend Index 2025 BYOAI figure not checked. Only the 2024 edition is confirmed.
- Harmonic full-year 2025 primary page not read. Figures come from search summary.

## 2. Documented incidents and regulator actions

### Takeaway
The public record holds few named employee-paste incidents. Samsung 2023 is still the reference case, and the clearest public-sector one is a 2024 Australian regulator finding on a child protection worker. European regulator action targets the AI vendors (Garante vs OpenAI, €15m), not employers. The cost side comes from IBM: shadow AI is linked to 1 in 5 breaches.

### Cited Findings
- **Samsung, Mar to Apr 2023 (older).** Within 3 weeks of lifting an internal ChatGPT ban, semiconductor staff leaked data at least 3 times: a full database download program's source code, code for yield and defect detection, and internal meeting notes turned into a presentation. Samsung capped uploads at 1,024 bytes per question as an emergency measure, then banned GenAI tools in May 2023. Source is an Economist Korea report, cited by others. — [The Register](https://www.theregister.com/2023/04/06/samsung_reportedly_leaked_its_own); [Dark Reading](https://darkreading.com/vulnerabilities-threats/samsung-engineers-sensitive-data-chatgpt-warnings-ai-use-workplace); [Fortune on bans at Apple, Goldman, Samsung](https://fortune.com/2023/05/19/chatgpt-banned-workplace-apple-goldman-risk-privacy/)
- **Victoria (Australia), child protection worker, reported Dec 2023, OVIC report Sep 2024 (non-European, but the closest care-sector analogue).** A Department of Families, Fairness and Housing worker put names and risk-assessment details about a child into ChatGPT to draft a court report. The output had inaccurate information that downplayed risk. OVIC ruled the entry an unauthorised disclosure. A review of one year of the unit's cases found 100 with indicators of ChatGPT use. **OVIC ordered the department to ban and block ChatGPT, Gemini and Copilot for child protection staff from 24 Sep 2024.** — [OVIC investigation](https://ovic.vic.gov.au/regulatory-action/investigation-into-the-use-of-chatgpt-by-a-child-protection-worker/); [report PDF](https://ovic.vic.gov.au/wp-content/uploads/2024/09/DFFH-ChatGPT-investigation-report-20240924.pdf)
- **Italian Garante vs OpenAI, 20 Dec 2024.** €15m fine: training on personal data without a legal basis, transparency failures, and not notifying the Garante of the 20 Mar 2023 breach (GDPR Art. 33). Plus a six-month public information campaign. Described as the first GenAI fine under GDPR. OpenAI called it disproportionate and said it would appeal. The Garante had blocked ChatGPT in Italy temporarily in 2023. Appeal outcome not found. — [Garante decision](https://www.garanteprivacy.it/home/docweb/-/docweb-display/print/10085432); [Euronews](https://www.euronews.com/2024/12/20/italys-privacy-watchdog-fines-openai-15-million-after-probe-into-chatgpt-data-collection); [Bloomberg Law](https://news.bloomberglaw.com/ip-law/openai-hit-with-first-ever-ai-gdpr-fine-by-italian-privacy-body)
- **Germany, DSK (Datenschutzkonferenz, joint body of German DPAs) guidance.** "KI und Datenschutz" Orientierungshilfe, 6 May 2024, aimed at controllers choosing and running LLM apps. Follow-ups: technical and organisational measures for AI systems (2025) and RAG systems (press release 17 Oct 2025). — [DSK press release May 2024](https://datenschutzkonferenz-online.de/media/pm/2024_05_06_DSK_PM_OH_KI_und_Datenschutz.pdf); [DSK OH KI-Systeme](https://datenschutzkonferenz-online.de/media/oh/DSK-OH_KI-Systeme.pdf)
- [VEN-adj] **IBM / Ponemon, Cost of a Data Breach 2025 (30 Jul 2025, global, IBM-funded).** **20% of studied organisations had a breach linked to shadow AI.** High shadow-AI use added an average of **$670,000** to breach cost. 13% reported breaches of AI models or apps, and 97% of those lacked proper AI access controls. 63% lacked AI governance policies. — [IBM newsroom](https://newsroom.ibm.com/2025-07-30-ibm-report-13-of-organizations-reported-breaches-of-ai-models-or-applications,-97-of-which-reported-lacking-proper-ai-access-controls); [IBM analysis](https://www.ibm.com/think/x-force/2025-cost-of-a-data-breach-navigating-ai). One outlet (ASIS) reports $200,000 instead of $670,000 for the shadow-AI cost add. — [ASIS](https://www.asisonline.org/security-management-magazine/latest-news/today-in-security/2025/july/global-data-breach-costs-drop/)

### Inferences
- Named European employee-paste incidents are almost absent from public record. That matters for a pitch: the pain is mostly *not knowing* (Gartner 69%, Bitkom 17% "suspect"), not public scandals.
- The OVIC case is a template for what a regulator does once it finds an incident: a forced block. That is the outcome compliance leads fear.
- EU enforcement so far hits the AI provider. No EU DPA fine on an *employer* for staff pasting data into ChatGPT was found.

### Gaps
- No documented European health care incident (staff pasting patient data into a public chatbot) was found in this pass. The searches for one returned nothing.
- EDPB, BfDI and CNIL guidance on employee GenAI use was not read in this pass.
- Status of OpenAI's appeal against the Garante fine is unknown.

## 3. What happens when companies block AI tools

### Takeaway
Bans leak. Nearly half of workers say they would keep using their own AI if banned (Software AG, 2024). Independent German research argues bans mainly hit engaged employees and that provided tools reduce shadow AI. No good independent survey found on how many European orgs block vs allow.

### Cited Findings
- [VEN] Software AG, Sep 2024 (6,000 knowledge workers, US/UK/DE): **46% would not give up their own AI tools even if their employer banned them.** — [SecurityWeek](https://www.securityweek.com/the-shadow-ai-surge-study-finds-50-of-workers-use-unapproved-ai-tools/); [eWeek](https://www.eweek.com/news/unauthorized-ai-use-surges-at-work/)
- [IND/VEN-adj] Melbourne/KPMG 2025: 57% hide their AI use, 48% use AI against policy. So policy alone doesn't stop use. — [KPMG](https://kpmg.com/au/en/insights/artificial-intelligence-ai/trust-in-ai-global-insights-2025.html)
- [IND] IW Köln 2026: authors argue against bans, which "would mainly affect engaged employees". Formally introduced tools are used regularly about twice as often and linked to higher self-reported productivity (citing Arntz et al. 2025). Where employers encourage AI but provide no tools, 47% use AI vs 10% where not encouraged. Larger firms may block better, which may explain their lower shadow-AI rate. — [IW Köln](https://www.iwkoeln.de/studien/barbara-engels-andrea-hammermann-schatten-ki-beschaeftigte-sind-schneller-als-ihre-betriebe.html)
- [IND] Bitkom 2025 recommends written policies on which AI tools may be used for which purpose, rather than bans. — [Bitkom](https://www.bitkom.org/Presse/Presseinformation/Beschaeftigte-nutzen-vermehrt-Schatten-KI)
- [VEN] Netskope Healthcare 2026: blocking is app-specific, not blanket. Most-blocked GenAI apps in health care: ZeroGPT (63% of orgs), Particular Audience (52%). ChatGPT, Copilot and Gemini are mostly allowed (68%, 63%, 57% of orgs use them). — [Netskope](https://threatlabs.netskope.com/reports/2026/threat-labs-report-healthcare-2026)
- [VEN, older] "75% of organisations worldwide implementing or considering bans on ChatGPT" is from a BlackBerry survey (2023). Only secondary reporting was found. — [TechRadar](https://techradar.com/pro/more-and-more-businesses-are-blocking-chatgpt-on-work-devices); [AHRI](https://www.ahri.com.au/articles/employers-consider-banning-chatgpt-at-work)
- Workaround behaviour is named by IBM and Kaspersky: staff move to personal phones or third-party sites and messaging-app bots that wrap the same models. Qualitative, vendor blogs. — [IBM](https://www.ibm.com/think/insights/security-risk-shadow-AI); [Kaspersky](https://kaspersky.com/blog/how-to-detect-disable-shadow-ai-in-enterprise/55952)
- Samsung's experience shows the cycle: ban, lift (11 Mar 2023), 3 leaks in 3 weeks, re-ban. — [The Register](https://www.theregister.com/2023/04/06/samsung_reportedly_leaked_its_own)

### Inferences
- Block vs allow is a false choice in the evidence: blocking pushes use to personal devices that DLP can't see. Allowing without controls produces the telemetry numbers in section 1. The gap is "allow, but route sensitive content elsewhere".
- IW's finding that shadow AI rises with employer encouragement means demand is outrunning sanctioned tools even in supportive firms.

### Gaps
- No independent 2025 to 2026 survey found with the share of European organisations that block public GenAI vs allow it.
- No quantified productivity loss from blocking found. IW cites a productivity link for provided tools, but that is not a cost-of-blocking figure.

## 4. Health care specifics in Europe (and Germany)

### Takeaway
GP use of GenAI in the UK is about 1 in 4 and mostly without training or policy. German hospital doctors' AI use is about 18%. German legal framing (GDPR Art. 9, §203 StGB) makes public chatbots a no-go for patient data, but no hard data on actual patient-data pasting in European hospitals was found.

### Cited Findings
- [IND, academic] UK GPs, Digital Health (journal), reported 18 Dec 2025 by Uppsala University. **About 1 in 4 UK GPs use GenAI (e.g. ChatGPT) in clinical practice, up from 20% in 2024. 95% report no formal training**, little employer guidance. — [Uppsala University](https://www.uu.se/en/department/womens-and-childrens-health/news/archive/2025-12-18-one-in-four-uk-gps-now-using-generative-ai-in-clinical-practice)
- [IND, academic, 2024] BMJ Health & Care Informatics, about 1,000 UK GPs: 20% use GenAI tools, ChatGPT the most common. Authors flagged patient-privacy risk and unclear vendor data use. Sample may not be representative. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11429366); [ScienceDaily](https://www.sciencedaily.com/releases/2024/09/240918124947.htm)
- [IND] Germany, Bitkom with Hartmannbund (doctors' association), 600 doctors: 18% of hospital doctors already use AI at work. The study did not define what respondents counted as AI. Year not confirmed from the source (Tagesspiegel Background, paywalled). — [Tagesspiegel Background](https://background.tagesspiegel.de/gesundheit-und-e-health/briefing/ki-aus-dem-schattendasein-holen)
- [IND, practitioner] German trauma surgeon (Ulm), KAS interview, undated: "Patient data must never be entered into ChatGPT", and no data-protection-compliant hospital-licensed local tool exists. — [Konrad-Adenauer-Stiftung](https://www.kas.de/de/interview/detail/-/content/chatgpt-im-krankenhaus)
- ICT&health (Feb 2025): data protection experts advise against entering patient data into ChatGPT. Storage in US data centres may conflict with GDPR. — [ICT&health](https://icthealth.org/news/what-happens-to-the-data-that-doctors-enter-in-chatgpt)
- Legal framing: health data is a special category under GDPR Art. 9, so Art. 6 alone is not enough. §203 StGB (professional secrecy, criminal) needs careful contract design when a third party processes the data. Law-firm source, not regulator. — [Kanzlei Herfurtner](https://kanzlei-herfurtner.de/ki-gesundheitsdaten/); Swiss canton of Zurich sandbox on professional secrecy and cloud for medical documentation — [Kanton Zürich](https://www.zh.ch/de/wirtschaft-arbeit/wirtschaftsstandort/innovation-sandbox/phase-ii/medizinische-dokumentation/2-datenschutz-berufsgeheimnis-und-die-cloud.html)
- [VEN] Netskope health care data (section 1): regulated health data is 89% of GenAI violations in health care, global sample. — [Netskope](https://threatlabs.netskope.com/reports/2026/threat-labs-report-healthcare-2026)

### Inferences
- The UK GP numbers (about 25% use, 95% untrained) plus Netskope's 89% regulated-data share suggest patient data does reach chatbots. But no European study measures it directly.
- In Germany, §203 StGB makes the individual clinician criminally liable, not only the employer. That raises personal stakes for staff and makes "routing" (keep patient data local) more valuable than "blocking".

### Gaps
- No German or EU survey found on nurses or care staff (Pflege) using ChatGPT with patient data.
- No published German hospital or care-provider AI policy was read in this pass. DKG and Bundesärztekammer positions not checked.
- No German DPA statement found that addresses §203 StGB and LLM chatbots directly. The DSK full texts should be checked.

## 5. What compliance leads say they need

### Takeaway
The evidence shows the gaps more than the stated needs: policies (31% to 42% in Europe), training (22% for all staff), and access controls (97% of AI-breached orgs lacked them). Analysts recommend usage policies, shadow-AI audits and GenAI checks in SaaS review. The AI Act adds a legal duty for AI literacy (Art. 4). No survey found that asks compliance leads directly what logging or audit evidence they need.

### Cited Findings
- [IND] ISACA Europe 2025: 31% have a formal, comprehensive AI policy. Training, where it exists, is often only for IT (35%). Training for all employees: 22%. — [ISACA 2025](https://www.isaca.org/about-us/newsroom/press-releases/2025/ai-use-is-outpacing-policy-and-governance-isaca-finds). 2026: 42% have such a policy. — [ISACA 2026](https://www.isaca.org/about-us/newsroom/press-releases/2026/a-third-of-european-organisations-dont-know-if-they-have-been-hit-by-an-ai-powered-cyberattack)
- [IND, analyst] Gartner (Nov 2025) recommends: enterprise-wide AI usage policies, regular audits for shadow AI, and GenAI risk checks in SaaS assessments. — [Gartner](https://www.gartner.com/en/newsroom/press-releases/2025-11-19-gartner-identifies-critical-genai-blind-spots-that-cios-must-urgently-address0)
- [VEN-adj] IBM 2025: 63% of breached orgs lacked AI governance policies. 97% of orgs with AI-related breaches lacked proper AI access controls. — [IBM newsroom](https://newsroom.ibm.com/2025-07-30-ibm-report-13-of-organizations-reported-breaches-of-ai-models-or-applications,-97-of-which-reported-lacking-proper-ai-access-controls)
- [VEN-adj] Microsoft WTI 2024: only 39% of users had AI training from their company. — [Microsoft](https://news.microsoft.com/source/2024/05/08/microsoft-and-linkedin-release-the-2024-work-trend-index-on-the-state-of-ai-at-work/)
- EU AI Act (Regulation (EU) 2024/1689): Art. 4 requires providers and deployers to ensure sufficient AI literacy of staff. It applies from 2 Feb 2025. Art. 26 sets deployer duties for high-risk systems, incl. human oversight and keeping logs. — [EUR-Lex, Regulation 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
- ISO/IEC 42001:2023 is the AI management system standard (published Dec 2023), the AI counterpart to the ISO 27001 management system. — [ISO](https://www.iso.org/standard/81230.html)

### Inferences
- What compliance leads lack is visibility and evidence: they *suspect* shadow AI (Gartner 69%, Bitkom 17% "suspect") but cannot prove what left. A log of what was routed where, per prompt, answers both GDPR Art. 30/33 questions and AI Act Art. 4/26 evidence needs.
- Training is the cheapest Art. 4 answer, and only 22% of European orgs train all staff. That is a gap auditors will ask about.

### Gaps
- No survey found that asks compliance or DPO leads what they need from tooling (logging, audit trail, ISO 42001 control mapping). This is the weakest part of the evidence. Interviews would fill it better than desk research.
- AI Act Art. 4 enforcement practice (national market surveillance authorities, fines) not researched.
- ENISA, EDPB and BfDI material not read in this pass.

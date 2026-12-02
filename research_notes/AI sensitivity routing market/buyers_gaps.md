# Buyers, budget, willingness to pay and gaps: tools that govern employee use of generative AI (state as of 30 Nov 2026)

Research scope: AI usage control (AIUC), AI DLP, AI gateways. 19 tool calls. Several primary pages (Gartner press releases, Tagesspiegel Background) returned HTTP 403, so some Gartner figures come via search snippets and trade press that quote Gartner. Flags: [VENDOR] = vendor or vendor blog claim, [VC] = VC survey, [ANALYST] = analyst firm, [PRESS-EST] = press estimate of an undisclosed price.

## 1. Market size and analyst categories

### Takeaway
Gartner now treats AI usage control as its own category. It is the fastest-growing slice of "securing AI": $749M in 2027, +73% growth, inside a $4.8B securing-AI market. AI governance platforms (a separate category) are $275M to $492M in 2026, depending on which Gartner release you read. The figures are small next to classic security budgets, which tells you this is still an add-on line, not a budget of its own.

### Cited Findings
- [ANALYST] Gartner, 26 Aug 2026: market for securing AI reaches $4.8B in 2027. AI usage control forecast $749M in 2027, the largest growth of any segment at 73%. More than half of enterprises expected to use dedicated AIUC technology by 2030. — [Gartner press release](https://www.gartner.com/en/newsroom/press-releases/2026-08-26-gartner-forecasts-the-market-for-securing-ai-will-reach-almost-5-billion-in-2027) (page returned 403; figures from search snippet and [IT Brief](https://itbrief.com.au/story/gartner-sees-securing-ai-market-hit-usd-4-8bn-in-2027))
- [ANALYST] Same release: AI governance platforms $275M in 2026 to $462M in 2027. — [IT Brief](https://itbrief.com.au/story/gartner-sees-securing-ai-market-hit-usd-4-8bn-in-2027)
- [ANALYST] Gartner, 17 Feb 2026: AI governance spending $492M in 2026, passing $1B by 2030, driven by regulation reaching 75% of world economies. Some outlets call it "AI data governance". This conflicts with the $275M 2026 figure above; the two releases likely scope the category differently. — [Gartner press release](https://gartner.com/en/newsroom/press-releases/2026-02-17-gartner-global-ai-regulations-fuel-billion-dollar-market-for-ai-governance-platforms); [Nemko](https://digital.nemko.com/news/ai-governance-platforms-market-to-surpass-1-billion-by-2030)
- [ANALYST] Gartner research trail on AIUC: "Innovation Insight for AI Usage Control" (23 Sep 2025, tells leaders to pilot); "Solution Criteria for AI Usage Control" (13 Jan 2026); "Select the Right AI Governance Platform and AI Usage Control Tools" (14 Jul 2026, splits the two); "Market Overview for AI Usage Control" (20 Aug 2026). Definition: tools that discover AI use, assess risk and enforce policy for employees using third-party AI apps. — [Gartner abstracts](https://www.gartner.com/en/documents/8286821); [Gartner Peer Insights AIUC market](https://www.gartner.com/reviews/market/ai-usage-control)
- [VENDOR citing ANALYST] Gartner reportedly tracks 50+ AIUC vendors, about 80% early-stage startups. — [Akamai blog](https://www.akamai.com/blog/ai/ai-usage-control-employee-ai-use-needs-own-category); [Harmonic blog](https://www.harmonic.security/resources/gartner-ai-usage-control-research-points-beyond-basic-discovery)
- [ANALYST] Gartner Market Guide for AI TRiSM exists as the umbrella category (distributed by Palo Alto). — [Palo Alto resource page](https://www.paloaltonetworks.com/resources/research/gartner-market-guide-for-ai-trust-risk-and-security-management)

### Inferences
- $749M across 50+ vendors in 2027 is about $15M average revenue per vendor. Consolidation (section 2) follows from that.
- MarketsandMarkets-style reports were not checked. Gartner's own forecasts are the better anchor: they have a stated category definition. Treat any "$X billion AI governance market" from report mills with care.

### Gaps
- Full Gartner text (methodology, Europe split, healthcare split) is paywalled.
- No Forrester or IDC sizing found for AIUC specifically.

## 2. Funding and acquisitions 2024 to 2026 (demand proxy)

### Takeaway
Large security platforms paid about $2B+ in 18 months (to Sep 2025) for AI security startups, mostly $100M to $650M tuck-ins, plus Veeam's $1.725B for Securiti. Buyers are SASE, endpoint and network vendors who need an "AI security story". That signals the category gets sold as a feature of existing platforms, not as a standalone budget.

### Cited Findings
- [ANALYST] Forrester (Jeff Pollard, 22 Sep 2025): eight vendors spent over $2.0B in 18 months. Palo Alto / Protect AI $650M; CrowdStrike / Pangea $260M; Cisco / Robust Intelligence ~$500M (est.); Check Point / Lakera ~$300M; F5 / CalypsoAI $180M; Cato Networks / Aim Security $300M to $350M; SentinelOne / Prompt Security ~$250M; Tenable / Apex ~$105M. Forrester's reason: acquirers buy talent and time to market and fear lacking an AI security story; sellers face sovereignty demands and CISO budget pressure. — [Forrester blog](https://www.forrester.com/blogs/securing-ais-ma-feeding-frenzy-is-on/)
- [PRESS-EST] Price ranges conflict: Protect AI $500M+ to $700M; Lakera $190M (CB Insights) vs $300M; Prompt Security $250M to $300M (Globes, >10x capital raised). — [BankInfoSecurity](https://bankinfosecurity.com/blogs/ai-security-goes-mainstream-as-vendors-spend-heavily-on-ma-p-3953); [SiliconANGLE](https://siliconangle.com/2025/08/05/sentinelone-acquires-ai-security-startup-prompt-security/); [CyberScoop](https://cyberscoop.com/check-point-lakera-acquistion-ai-security/)
- Veeam agreed to buy Securiti AI for $1.725B, its largest deal and its entry into AI security. — [CyberScoop](https://cyberscoop.com/veeam-securiti-ai-acquisition/)
- [PRESS-EST] Varonis / AllTrue.ai ~$150M (WSJ); CrowdStrike / Fiddler AI + Dreadnode ~$495M combined. — [SecurityWeek](https://www.securityweek.com/varonis-acquisition-of-alltrue-ai-valued-at-150-million/); [SecurityWeek](https://securityweek.com/crowdstrike-reportedly-paying-495-million-for-ai-security-firms-fiddler-dreadnode)
- Zscaler acquired SPLX (terms not found). LayerX is now part of Akamai (sold as Akamai Workforce Protector). — [Forrester/SecurityWeek roundups](https://www.securityweek.com/cybersecurity-ma-roundup-45-deals-announced-in-october-2025/); [aisecurityplatform.com review](https://aisecurityplatform.com/reviews/layerx-akamai/)
- Harmonic Security (pure-play employee AI governance, London/SF): seed $7M (Oct 2023), Series A $17.5M (Oct 2024, Next47), Series B $50M (14 Oct 2026, Crosspoint Capital, oversubscribed). Total ~$76M. — [SecurityWeek](https://securityweek.com/harmonic-security-raises-50-million-for-workforce-ai-protection); [Tech Funding News](https://techfundingnews.com/harmonic-security-raises-50m-series-b-crosspoint-capital-ai-governance/)
- European sovereign-AI gateway and infra rounds are small: Velatir (DK) €5M seed, Aug 2026, sells "control over AI use and data flows on European infrastructure"; Berget AI (SE) ~€2.1M; TensorX (IE) €8M. Nexos.ai (LT) is an AI gateway that says it will use funding to add private models for sensitive data. — [The Next Web, Velatir](https://thenextweb.com/news/velatir-5m-seed-european-ai-control); [tech.eu, Berget](https://tech.eu/2026/02/02/swedish-startup-berget-ai-lands-2-1m-as-demand-grows-for-sovereign-ai-in-europe/); [TNW, TensorX](https://thenextweb.com/news/tensorx-8-million-sovereign-ai-infrastructure); [TechCrunch, Nexos.ai](https://techcrunch.com/?p=3059683)

### Inferences
- Exit path for a new entrant is acquisition by a SASE/endpoint/DLP platform, at roughly 10x capital raised for the 2025 cohort. The 2025 window may be closing: most large platforms now own an AI security startup.
- European pure-play money is seed-sized. Sovereignty demand exists, but has not yet produced large rounds.

### Gaps
- Cato/Aim and Zscaler/SPLX prices: only Forrester's range for Cato; nothing for SPLX.
- Nexos.ai round size not confirmed in sources read.

## 3. Pricing and contract sizes

### Takeaway
List prices sit at roughly $8 to $15 per user per month for standalone AI DLP / AIUC, with 50 to 200-seat minimums. Bundled add-ons to existing DLP/SASE run about $5 to $12 per user per month. Per-request pricing for employee-facing tools was not found. Most vendors are quote-only.

### Cited Findings
- Harmonic Security, AWS Marketplace: $163 per user per year (≈$13.60/month), 200-user minimum, so a floor of ~$32.6k/year. — [datalosspreventionreport.com summary of AWS listing](https://datalosspreventionreport.com/ai-dlp)
- LayerX (pre-Akamai), AWS Marketplace: $8.50 per user per month, 50-user minimum (~$5.1k/year floor). — [same](https://datalosspreventionreport.com/ai-dlp)
- [VENDOR/aggregator estimates, unverified] Nightfall $5 to $15 per user per month; standalone AI DLP (Nightfall, Cyberhaven) $15 to $25; AI add-ons inside Purview or Zscaler $5 to $12 over base DLP. Nightfall is officially quote-only with a 7-day proof of value. — [datalosspreventiontools.com](https://datalosspreventiontools.com/ai-dlp); [Teramind](https://www.teramind.co/blog/enterprise-ai-data-loss-prevention-tools/); [UnderDefense](https://underdefense.com/blog/dlp-solutions/)
- Prompt Security pricing is sales-led and now inside SentinelOne. — [StackHawk](https://www.stackhawk.com/blog/best-ai-security-platforms/)

### Inferences
- For a 200-person European company: ~€20k to €35k a year for a standalone tool. That is above the €500/month solo-approval threshold common in mid-size firms, so it needs a budget owner (CISO, IT head or CFO).
- For a care home group with 1,000+ mostly frontline staff, per-seat pricing is a poor fit. Many staff have no corporate laptop. Per-request or per-site pricing may be a gap.

### Gaps
- No public median contract size (ACV) for AIUC deals. No per-request pricing for employee-traffic gateways found.

## 4. Documented shortcomings of current tools

### Takeaway
The best-evidenced gaps: (a) blocking pushes use to personal devices and other apps; (b) regex and pre-built DLP rules produce many false positives; (c) URL blocks cannot tell personal ChatGPT from the enterprise tenant; (d) browser-based controls miss agent, MCP and API traffic. Latency, cost and audit-evidence complaints were not found in user forums. Reddit/HN user threads did not show up in search; most evidence is vendor-authored.

### Cited Findings
- [VENDOR survey] UpGuard State of Shadow AI (2025): 41% of employees find a way around blocked AI apps. — [cited via Reco](https://www.reco.ai/ciso-hub/blocking-chatgpt-didnt-work)
- [VENDOR] Reco (Jan 2026): after ChatGPT was blocked, employees moved to Otter.ai, Claude, Perplexity and many niche apps. — [Reco](https://www.reco.ai/ciso-hub/blocking-chatgpt-didnt-work)
- [VENDOR] Netskope Cloud and Threat Report 2026: 90% of organisations block at least one genAI app, 10 on average. — [via dope.security stats roundup](https://dope.security/post/shadow-ai-statistics)
- [ANALYST] Gartner survey of 302 cybersecurity leaders: 69% suspect or have evidence employees use prohibited public genAI. — [via dope.security](https://dope.security/post/shadow-ai-statistics)
- [VENDOR] Personal ChatGPT and ChatGPT Enterprise share a domain, so URL/DNS blocks hit both. Blocking everything "moves [shadow AI] to devices you can't see." — [dope.security](https://dope.security/post/shadow-ai-prevention-tools)
- Netskope community user: DLP without forensics is "extremely risky" because pre-built DLP profiles have "an extremely high ratio of false-positives"; verify matches before turning on block. — [Netskope community](https://community.netskope.com/dlp-7/netskope-dlp-when-posting-on-chatgpt-578)
- [VENDOR] Cloudflare says DLP detection has "a high rate of false positives" that leads to review fatigue, and added confidence thresholds for AI prompt detection. — [Cloudflare blog](https://blog.cloudflare.com/es-es/improving-data-loss-prevention-accuracy-with-ai-context-analysis)
- [Open source] privacy-gate-llm: argues regex and entity tools miss health data and credentials written as plain English; offers a LiteLLM guardrail. — [GitHub](https://github.com/YauhenBichel/privacy-gate-llm)
- [Industry body] CSA (Apr 2026): DLP and EDR sit below browser activity, so prompt submissions, copy-paste and extension interception can fall outside inspection. — [CSA research note](https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/04/CSA_research_note_ai-browser-extension-security-gaps_20260411-csa-styled.pdf)
- [VENDOR] Nightfall: agent traffic over MCP does not produce the signals legacy DLP was built for; many MCP servers ship with minimal auth. — [Nightfall](https://nightfall.ai/blog/browser-ai-plugins-agentic-ai-and-mcp-the-3-blind-spots-legacy-dlp-cant-see)
- [ANALYST] Forrester: legacy tools lack coverage of AI-specific data leakage; platform integrations of acquired startups "will take time"; agentic AI is the next gap. — [Forrester](https://www.forrester.com/blogs/securing-ais-ma-feeding-frenzy-is-on/)
- [VENDOR] Forrester notes early-stage vendors struggle to meet sovereignty requirements, one reason they sell. — [Forrester](https://www.forrester.com/blogs/securing-ais-ma-feeding-frenzy-is-on/)

### Inferences
- The "block drives shadow AI" claim is repeated across vendors and has one survey number (41%). It is directionally solid but not independently measured.
- The EU-residency gap is a fair inference: most AIUC vendors are US/Israeli and route inspection through their cloud. That is not proven from user reviews.

### Gaps
- No Reddit r/sysadmin or Hacker News threads surfaced. G2 and Gartner Peer Insights reviews were not readable (gated). User-side complaints on latency, cost or missing audit evidence: no source found.

## 5. Demand for "answer on a private / open-weight model instead of blocking"

### Takeaway
The pattern exists in documentation, patents, research and open-source code. Incumbents ship "redirect to an approved tool" (a user nudge), not automatic answer-on-a-local-model. No surveyed buyer asks for it by name. Enterprise use of open-weight models fell in 2025 (Menlo). So the feature is plausible and partly unclaimed, but demand is inferred, not measured.

### Cited Findings
- AI gateway guide lists four actions when PII is found: strip, mask, block, or "route the request to a local model that never sends data to an external API." — [NeuralTrust](https://neuraltrust.ai/blog/ai-gateways-data-sovereignty)
- USPTO patent 12579347: PII detection can lead the gateway to route the request to an internally hosted model. — [USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12579347)
- arXiv LLM-Redactor (2026), eight techniques compared: best setup is route locally when possible, redact and rephrase the rest. 0.6% combined PII leak, zero exact leaks in 500 samples. — [arXiv 2604.12064](https://arxiv.org/html/2604.12064v1)
- Envoy-based enterprise gateway paper: redaction is simple but can distort the task. — [arXiv 2610.35509](https://arxiv.org/pdf/2610.35509)
- [Buyer guide] Better products "steer users to an approved tool and only block sensitive data"; block-only policies push use to personal devices. — [NHIMG buyer's guide](https://nhimg.org/ai-usage-control-and-shadow-ai-buyers-guide)
- [Secondary] Netskope One can "block or redirect requests to approved services". Push Security uses in-browser prompts that point to sanctioned tools before hard blocks. A startup (Unseen Security) markets "redirect users from shadow AI to approved AI". — [Venn overview](https://www.venn.com/learn/ai-data-security/top-access-controls-to-ai-tools/); [Push Security](https://pushsecurity.com/blog/the-top-10-shadow-ai-discovery-and-governance-tools); [Unseen Security](https://www.unseensecurity.ai/reroute-users)
- Nexos.ai (EU gateway) plans to add private models for sensitive data. — [TechCrunch](https://techcrunch.com/?p=3059683)
- [VC] Menlo Ventures, Dec 2025 (~500 US decision-makers): open-source LLM adoption fell from 19% to 11%. Mid-2025: 13% of workloads. Reasons: 9 to 12 months behind frontier, deployment complexity, reluctance to use Chinese model APIs. — [Menlo Ventures](https://menlovc.com/perspective/2025-the-state-of-generative-AI-in-the-enterprise/); [Menlo mid-year](https://menlovc.com/2025-mid-year-llm-market-update/)
- [VC] a16z CIO survey 2025: open-source adoption higher at large enterprises, driven by on-prem preference for data security and compliance. Enterprises moving to "routing across models for different tasks". 2024 survey: control of proprietary data outweighed cost as the reason to adopt open source. — [a16z 2025](https://a16z.com/ai-enterprise-2025/); [a16z 2024](https://a16z.com/generative-ai-enterprise-2024/)
- [Consultancy] Accenture: 62% of European organisations seek sovereign AI solutions. — [via Crunchbase/HumanX coverage](https://news.crunchbase.com/ai/humanx-amsterdam-europe-sovereign-ai-user-push/)
- Universitätsklinikum Leipzig launched an in-house AI platform run fully in its own data centre (Mar 2026), for data protection. — [Ärzteblatt](https://www.aerzteblatt.de/themen/unikliniken/universitatsklinikum-leipzig-setzt-auf-hausinterne-ki-plattform-70f5b9c9-0b19-490a-af84-671b4f4553f4)

### Inferences
- Two signals point opposite ways. Model routing and sovereignty demand are rising (a16z, Accenture, Leipzig). Open-weight share in US enterprises is falling (Menlo). Read together: buyers want the privacy outcome but not the job of running open models. A product that hides the open model behind the gateway fits that.
- Incumbents' "redirect" sends the user to another tool. Answering in place on a private model removes a step. No incumbent was found doing this by default for employee traffic. Not proven absent.
- Main objection a buyer will raise: answer quality on the open model is lower (Menlo's 9 to 12 month gap). The pitch needs a quality number for the routed cases.

### Gaps
- No survey asks buyers whether they want "answer locally instead of block". No paying customer evidence found.
- Did not check whether Harmonic, Prompt Security (SentinelOne) or Microsoft Purview offer auto-routing to a private model.

## 6. Buyer in mid-size European companies and health care

### Takeaway
AIUC is bought by security (CISO / IT security) as an extension of DLP or SASE. AI governance is owned by privacy and legal (22% each per IAPP), often reporting to the general counsel. In mid-size European firms and care providers, one person may hold IT, DPO and compliance roles. Clinical staff use consumer chatbots widely, and some hospitals answer with in-house platforms rather than buying a control tool.

### Cited Findings
- [Industry body] IAPP AI Governance Profession Report 2025 (671 respondents, surveyed spring 2024): privacy and legal/compliance are the most common primary owners of AI governance, 22% each. Departments report to general counsel (23%), CEO (17%), CIO (14%). 39% have an AI governance committee. "There isn't a consistent model yet." — [IAPP infographic](https://assets.contentstack.io/v3/assets/bltd4dd5b2d705252bc/bltc1f75dd67103120c/ai_governance_profession_report_infographic_2025.pdf); [Captain Compliance summary](https://captaincompliance.com/education/ai-governance-is-becoming-a-real-profession-and-companies-need-to-decide-who-actually-owns-it/); [AdExchanger](https://www.adexchanger.com/data-privacy-roundup/who-actually-owns-ai-governance/)
- [Industry body] IAPP Salary and Jobs Report 2025-26: 68% of privacy professionals have taken on AI governance work. — [via IAPP news](https://iapp.org/news/a/when-ai-governance-lands-on-privacy-s-desk)
- [ANALYST] Gartner frames AIUC for "security architects" and "cybersecurity and AI leaders", i.e. security buys the enforcement tool. — [Gartner abstracts](https://www.gartner.com/en/documents/8286821)
- [ANALYST] Forrester: CISO budget pressure is a reason small vendors sell to platforms. — [Forrester](https://www.forrester.com/blogs/securing-ais-ma-feeding-frenzy-is-on/)
- Germany: Bitkom and Hartmannbund surveyed 600 doctors on AI use; the sector talks of "Schatten-KI". — [Tagesspiegel Background](https://background.tagesspiegel.de/gesundheit-und-e-health/briefing/ki-aus-dem-schattendasein-holen) (paywalled, snippet only)
- [VENDOR, weak] State of Nursing Report 2026 (2,240 nurses): AI use nearly tripled in a year; 65% of nurses using AI use consumer chatbots, not clinic-approved tools. — [findskill.ai](https://findskill.ai/de/blog/pflege-ki-keine-zeitersparnis/)
- Konrad-Adenauer-Stiftung workshop: unclear rules on using and pseudonymising health data block hospital AI projects. — [KAS](https://www.kas.de/vi/veranstaltungsberichte/detail/-/content/wie-ki-den-krankenhausalltag-veraendern-koennte)
- German hospitals demand data access, legal certainty and funding for AI. — [heise](https://heise.de/-10829847)

### Inferences
- Two buying paths. Security path: CISO adds AIUC to a Netskope/Zscaler/Palo Alto contract, so a startup competes with a bundle at $5 to $12 per seat. Privacy path: DPO or compliance needs proof of GDPR/Art. 9 handling and audit evidence; this path has less budget but a clearer pain in health care.
- Care homes in Germany rarely have a CISO. The likely decider is the managing director with an external DPO and an IT service provider. Expect the IT provider (MSP) to be the channel. This is an inference, not sourced.
- The AI Act's inventory duty (KI-Inventur) gives hospitals a reason to buy discovery first. — [Tagesspiegel Background](https://background.tagesspiegel.de/gesundheit-und-e-health/briefing/ai-act-macht-ki-inventur-erforderlich)

### Gaps
- No source on which budget line AIUC sits in (security vs IT vs compliance) with numbers.
- No source on how German care home operators (Pflegeheimträger) buy IT security tools. No DPO statement banning ChatGPT in a hospital found.
- No European-specific willingness-to-pay data.

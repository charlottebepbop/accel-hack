# Existing solutions that inspect or control employee prompts to LLMs (as of 30 Nov 2026)

All pages read 2026-11-30 unless noted. "Vendor claim" = from the vendor's own marketing, not independently tested. Many search-summary findings come from aggregator or competitor pages and are flagged as such. About 18 tool calls were used, so coverage is broad, not deep, for the security vendors.

## 1. AI gateways: what they do on a sensitive prompt, and can they route instead of block?

### Takeaway
Gateways sit in the API path (developer traffic, not employee browser traffic). Most offer block or redact/mask. Only LiteLLM ships a documented, named feature that routes a sensitive request to an on-prem model with the prompt unchanged. Portkey can do it by config (guardrail deny returns 446, and a fallback on 446 sends the request to another target). Cloudflare, Kong, Gravitee and Azure APIM block or redact only.

### Cited Findings
**LiteLLM (open source proxy, Python)**
- Built-in guardrail `sensitive_data_routing`: "Detects sensitive data with regex / keyword matching and reroutes the request to an on-premise model." Runs `pre_call` only, before model selection; rewrites the target to `on_premise_model` (any model group: vLLM, Ollama, self-hosted OpenAI-compatible). — [LiteLLM docs, Sensitive Data Routing](https://docs.litellm.ai/docs/proxy/guardrails/sensitive_data_routing)
- "The prompt is sent through unchanged, so nothing is blocked or redacted." Detection: prebuilt patterns (`us_ssn`, `credit_card`, `email`), custom regex, keywords. No external API calls. — [same](https://docs.litellm.ai/docs/proxy/guardrails/sensitive_data_routing)
- `sticky_session` (default on): "Once sensitive data appears in a session, every following turn in that session is also routed on-premise." TTL default 14400 s; pin shared via Redis across workers. Client must send a stable session id. — [same](https://docs.litellm.ai/docs/proxy/guardrails/sensitive_data_routing)
- The page does not mark it enterprise-only (unlike "Secret Detection/Redaction", which is marked Enterprise-only) and gives no version or release date. — [same](https://docs.litellm.ai/docs/proxy/guardrails/sensitive_data_routing)
- Separate Presidio guardrail: actions MASK (placeholder like `<PERSON>`) or BLOCK (returns `BlockedPiiEntityError`). Modes `pre_call`, `post_call`, `logging_only`, `pre_mcp_call`. `output_parse_pii` restores masked tokens in the response. Language configurable (en, es, de documented). Needs self-deployed Presidio Analyzer + Anonymizer containers. — [LiteLLM docs, Presidio PII masking](https://docs.litellm.ai/docs/proxy/guardrails/pii_masking_v2)

**Portkey (AI gateway, SaaS or self-hosted OSS gateway)**
- Guardrail actions: `async` (default TRUE, no verdict-based orchestration), `deny` (TRUE: "the request will be killed with a 446 status code"; FALSE: "the request will STILL be sent, but with a 246 status code"), sequential/parallel, feedback on success/failure. — [Portkey docs, Guardrails](https://portkey.ai/docs/product/guardrails)
- Docs show a fallback config with `"on_status_codes": [246, 446]`, two targets and `input_guardrails`. So a failed input guardrail can send the request to a second target. Only the example shows this; no prose describes it. Not triggered for streaming output guardrails. — [same](https://portkey.ai/docs/product/guardrails)
- PII redaction: "Redact PII" toggle on some guardrails; replaces values with numbered placeholders like `{{EMAIL_ADDRESS_1}}`; regex guardrail can also redact. Redaction is one-way; built-in patterns not customizable. — [Portkey PII redaction](https://portkey.ai/docs/product/guardrails/pii-redaction); [Portkey security/pii](https://portkey.ai/docs/product/security/pii)
- Guardrail tiers: Developer = BASIC; Production = BASIC, PARTNER, PRO; Enterprise = all + custom. — [Portkey docs, Guardrails](https://portkey.ai/docs/product/guardrails)

**Cloudflare AI Gateway**
- DLP uses the same detection profiles as Cloudflare One DLP (predefined and custom, shared at account level). Outcomes: Pass, Flag (findings in `cf-aig-dlp` header and logs, response still delivered), Block ("discarded and replaced with a DLP error response (status 400)"). — [Cloudflare docs, AI Gateway DLP](https://developers.cloudflare.com/ai-gateway/features/dlp/)
- No per-request bypass; DLP applies to every request through a gateway. To vary behavior, docs say "create separate gateways with different DLP configurations" and route in your app. No routing-instead-of-block feature. — [same](https://developers.cloudflare.com/ai-gateway/features/dlp/)
- Binary data in multipart payloads is not inspected. — [Cloudflare DLP setup (search summary)](https://developers.cloudflare.com/ai-gateway/features/dlp/set-up-dlp)
- Separate product: Cloudflare One (SASE) "AI prompt protection" (changelog 25 Aug 2025) detects prompts to ChatGPT, Claude, Gemini, Perplexity by topic (PII, source code, credentials, financial) and can block per app and user action. — [Cloudflare changelog 2025-08-25](https://developers.cloudflare.com/changelog/post/2025-08-25-ai-prompt-protection/); [Cloudflare blog](https://blog.cloudflare.com/ai-prompt-protection)

**Kong AI Gateway**
- AI PII Sanitizer plugin sanitizes request bodies before upstream, optionally responses. Detection runs in a separate container (`kong/ai-pii-service`). Config `redact_type` (`placeholder`, `synthetic`) and `recover_redacted` flag. — [Kong AI Sanitizer](https://developer.konghq.com/plugins/ai-sanitizer/)
- Kong pages conflict: one says the image is private (contact support), another says no auth needed; one says Enterprise-only; one marks "Incompatible with on-prem". — [Kong how-to](https://developer.konghq.com/ai-gateway/protect-sensitive-information-with-ai/); [Kong docs](https://docs.konghq.com/plugins/ai-sanitizer)

**Gravitee**
- PII Filtering policy (since 4.11) detects and redacts in requests and responses; needs an "AI Model Token Classification" resource (ML classifier) on the LLM Proxy; request filtering always on. Requires enterprise license with the agent-mesh pack. — [Gravitee PII Filtering docs](https://documentation.gravitee.io/apim/create-and-configure-apis/apply-policies/policy-reference/pii-filtering); [Gravitee 4.11 blog](https://www.gravitee.io/blog/gravitee-4.11-protect-optimise-and-govern-your-ai-stack)

**Azure API Management (AI gateway)**
- `llm-content-safety` policy sends prompts to Azure AI Content Safety before the backend LLM; on detection "API Management blocks the request and returns a 403". 10,000-character limit. Covers MCP tools and A2A APIs too. — [Microsoft Learn, llm-content-safety](https://learn.microsoft.com/en-gb/azure/api-management/llm-content-safety-policy)
- No native PII policy. A third-party blog says APIM GenAI policies "none of them do PII"; workaround = call Azure AI Language PII detection from an inbound policy. — [Medium, Rajguru](https://medium.com/@manoranjan.rajguru/masking-pii-in-azure-api-management-before-it-ever-reaches-azure-openai-3f3e649e71af)

**OpenRouter (model marketplace router)**
- Privacy routing is by provider policy, not prompt content: `data_collection: "deny"` restricts to providers that "do not collect user data"; `zdr: true` routes "only ... to ZDR endpoints". — [OpenRouter provider routing](https://openrouter.ai/docs/features/provider-routing)
- EU residency on Business and Enterprise plans via `https://eu.openrouter.ai`; prompts "processed entirely within that region". Default routing weighs price, throughput, latency, reliability; no content-sensitivity routing described. — [same](https://openrouter.ai/docs/features/provider-routing)

### Inferences
- Routing on sensitivity is a gateway config detail in LiteLLM and Portkey, not a product. Both depend on weak detection: LiteLLM's router is regex/keyword only; Portkey depends on which guardrail fires.
- None of the gateways sit in the employee chat UI path. They cover apps and agents that call the API, not someone pasting into ChatGPT.
- Gateway "route" today means one fixed fallback model. No gateway found picks among local models by data class, or explains to the user why the route changed.

### Gaps
- No LiteLLM release date or license tier for `sensitive_data_routing`.
- Cloudflare AI Gateway DLP plan requirement not stated on the page read.
- Martian and NotDiamond: not searched in depth. No evidence found that either routes on sensitivity; both are known as quality/cost routers (from training, unverified here).
- Kong restore (`recover_redacted`) mechanics not confirmed.

## 2. AI security / prompt DLP vendors (employee-facing)

### Takeaway
The employee side is held by SSE/SASE and DLP vendors (Zscaler, Netskope, Palo Alto, Cloudflare One, Microsoft Purview) plus browser-extension specialists (Harmonic, Nightfall, Island). Actions are block, warn/coach, redact. None found routes the prompt to a different (local) model. Detection is now mostly ML/LLM classifiers on top of classic DLP patterns, per vendor claims.

### Cited Findings
- **Microsoft Purview**: inline protection in Edge for Business blocks typed prompts with sensitive data to ChatGPT, Gemini, DeepSeek; native in Edge, works without endpoint DLP. Announced as preview (2025). — [Microsoft Tech Community](https://techcommunity.microsoft.com/blog/microsoft-security-blog/-/4395071)
- Purview browser DLP for managed device to unmanaged AI app in Edge is a pay-as-you-go feature. Applies to consumer ChatGPT/Copilot; enterprise versions have separate guidance. — [Microsoft Learn, browser DLP](https://learn.microsoft.com/en-us/purview/dlp-browser-dlp-learn); [Microsoft Learn, AI other apps](https://learn.microsoft.com/en-us/Purview/ai-other-apps)
- **Zscaler**: context-aware DLP reads the prompt and chooses allow, redact, or block by user, app, data type; admins can allow, block, or coach access per user/group. Vendor claim. — [Zscaler blog](https://www.zscaler.com/de/blogs/product-insights/secure-generative-ai-usage-in-enterprise); [Zscaler white paper](https://www.zscaler.com/resources/white-papers/ai-content-filtering-governance-practices-zscaler.pdf)
- Competitor claim: Zscaler prompt DLP needs the Data Protection add-on; Palo Alto AI Access Security needs AI Access-X or CASB-X plus Enterprise DLP for inline prompt inspection. — [dope.security (competitor)](https://dope.security/post/best-dlp-generative-ai-prompts-2026)
- **Netskope**: coach-first (coaching message before hard block), redact where feasible; same CASB/DLP controls as SaaS. Vendor community post. — [Netskope community](https://community.netskope.com/inside-netskope-22/securing-saas-and-genai-without-saying-no-8705)
- **Harmonic Security**: browser extension inventories AI use incl. embedded AI in apps (Canva, Grammarly), detects personal vs enterprise account; on intervention shows a nudge "offering a safer path". Extended to desktop AI apps and an MCP Gateway. No evidence it reroutes prompts. — [Harmonic browser solution](https://www.harmonic.security/solution/browser-based-genai-security); [Harmonic Protect](https://harmonic.security/products/protect)
- **Island** (enterprise browser): claims to "automatically sanitize prompts by masking PII" and redact PII in prompts, files, tool calls. Vendor claim. — [Island AI](https://www.island.io/product/ai)
- **Cisco AI Defense**: only an old (~early 2025) article found: stops PII reaching customer models. — [Network World](https://www.networkworld.com/article/3803307/cisco-offers-ai-application-visibility-access-control-threat-defense.html)
- **Skyflow** LLM Privacy Vault (May 2023): detects, tokenizes, sends de-identified prompt, re-identifies the response; detokenize under zero-trust access. Vendor claims no quality loss. — [Skyflow docs](https://docs.skyflow.com/docs/fundamentals/patterns/llm-privacy); [Business Wire 2023](https://www.businesswire.com/news/home/20230518005391/en/Skyflow-launches-Skyflow-GPT-Privacy-Vault)
- **Lakera** (now Check Point) and **Prompt Security** (now SentinelOne): focus on prompt injection and GenAI firewall; details not fetched. — [appsecsanta Prompt Security](https://appsecsanta.com/prompt-security); [appsecsanta Lakera](https://appsecsanta.com/lakera)

### Inferences
- The employee-facing market treats a sensitive prompt as something to stop or scrub. "Send it to a model we trust instead" is absent from every vendor page found. That is the open slot.
- Redact-then-send breaks tasks that need the sensitive fact (e.g. a resident's diagnosis). Routing keeps the content intact; that is the argument against redaction-only tools.

### Gaps
- Not covered: Nightfall detection mechanics, Private AI, Tonic Textual, Protect AI/Prisma AIRS, Palo Alto own docs, Prompt Security product docs. No call budget left.
- No independent tests of detection accuracy for any vendor were found.
- EU data residency: only OpenRouter (EU endpoint) was confirmed. Cloudflare, Zscaler, Netskope, Microsoft have EU regions in general, but not confirmed for these features in this pass.

## 3. Who explicitly routes sensitive requests to a local or open-weight model?

### Takeaway
Commercial: LiteLLM (named feature) and Portkey (by fallback config). Everything else is open source hobby projects or 2025-2026 research papers. No funded startup was found selling a "privacy router" to enterprises.

### Cited Findings
- LiteLLM `sensitive_data_routing` (see section 1). — [LiteLLM](https://docs.litellm.ai/docs/proxy/guardrails/sensitive_data_routing)
- Portkey guardrail 446 + fallback (see section 1). — [Portkey](https://portkey.ai/docs/product/guardrails)
- Privacy-Router (GitHub): OpenAI-compatible proxy + Python SDK; PII, secrets, financial data stay on local Ollama, clean requests go to cheapest cloud model. Keyword rules may over-route health/banking questions; optional Presidio adapter. — [GitHub Lusifer23444/Privacy-Router](https://github.com/Lusifer23444/Privacy-Router)
- llm-cluster-router PR #103: personal payloads served only by local nodes; returns 503 instead of falling back to cloud (fail closed); opt-in. — [GitHub PR](https://github.com/nfsarch33/llm-cluster-router/pull/103)
- Privacy-Aware-LLM-Routing (GitHub, research): chunk-level, Transformer actor-critic + PPO, PII chunks stay local; claims 0.00% PII leakage (author claim). — [GitHub omronte](https://github.com/omronte/Privacy-Aware-LLM-Routing)
- Privacy-R1 (arXiv 2510.16054): RL agent decides chunk by chunk what goes to a remote model; shields replaceable PII, may reveal task-critical PII. — [arXiv](https://arxiv.org/html/2510.16054v2)
- Classifier-gated multi-tier routing (arXiv 2606.31163): PII queries routed to local endpoints before any LLM compute; authors note a misclassified PII query could leak. — [arXiv](https://arxiv.org/pdf/2606.31163)
- Vela-1.0-Encoder-307M-PII (Hugging Face, "llm-semantic-router"): span detector intended to feed redaction or privacy-aware routing. — [Hugging Face](https://huggingface.co/llm-semantic-router/Vela-1.0-Encoder-307M-PII)
- DEV write-up: three tiers (cloud / cloud after pseudonymization / local only), regex classifier, SHA-256 pseudonymizer. — [DEV Community](https://dev.to/micelclaw/pii-aware-routing-how-to-use-cloud-ai-and-keep-your-sensitive-data-local-1m40)

### Inferences
- The idea is known and cheap to copy at the regex level. A defensible edge would be detection quality (health context, German, care domain), fail-closed behavior, and an audit trail, not the routing switch itself.
- The recurring failure mode in every source is the classifier: false negatives leak, false positives over-route. Any pitch should show measured numbers on both.

### Gaps
- Martian, NotDiamond, Tonic Textual not checked for a sensitivity mode.

## 4. Public pricing

### Takeaway
Gateways publish prices; security vendors mostly do not. Most figures below come from aggregators, not vendor pages.

### Cited Findings
- Portkey: Developer free (10k logs/month, 3-day retention); Production $49/month for 100k logs, $9 per extra 100k; Enterprise custom; OSS gateway free to self-host. Aggregator figures. — [llmtools.cc](https://llmtools.cc/blog/portkey-pricing/); [aitoolpick](https://aitoolpick.org/blog/portkey-pricing-2026/)
- LiteLLM: open source proxy; some guardrails Enterprise-only (see section 1). — [LiteLLM docs](https://docs.litellm.ai/docs/proxy/guardrails/sensitive_data_routing)
- Nightfall: vendor page says per user per year, amounts not shown. AWS Marketplace figures via third party: Foundation $195, Premier $275, AI and Agents add-on $80 per user/year. — [Nightfall pricing](https://www.nightfall.ai/pricing); [rfp.wiki](https://www.rfp.wiki/it-security/data-loss-prevention/nightfall)
- Lakera Guard: free Community tier (reported 10k requests/month); paid quote-only; third-party figures conflict ($99/month starter vs $1k-5k). Possibly stale after Check Point deal. — [promptinjectioncost.com](https://promptinjectioncost.com/lakera-pricing); [cipherssecurity](https://cipherssecurity.com/lakera-guard-pricing-2026/)
- Microsoft Purview Edge browser DLP for unmanaged AI apps: pay-as-you-go (rate not found). — [Microsoft Learn](https://learn.microsoft.com/en-us/purview/dlp-browser-dlp-learn)
- Gravitee PII filtering: enterprise license + agent-mesh pack (price not public). — [Gravitee docs](https://documentation.gravitee.io/apim/create-and-configure-apis/apply-policies/policy-reference/pii-filtering)

### Inferences
- Per-user per-year pricing in the ~$200-350 range (Nightfall) is the closest public anchor for employee prompt DLP.

### Gaps
- Not public or not found: Zscaler, Netskope, Palo Alto, Harmonic, Island, Prompt Security, Cisco AI Defense, Kong AI Gateway, Cloudflare AI Gateway DLP tier.

## 5. Funding and acquisitions 2024-2026

### Takeaway
2025 was a consolidation year: large security vendors bought most standalone AI-security startups. Workforce-AI controls still raise large rounds (Harmonic).

### Cited Findings
- Palo Alto Networks completed Protect AI acquisition 22 Jul 2025, folded into Prisma AIRS; price estimate $500-700M is unverified. — [devidevs](https://devidevs.com/blog/2026-03-19-ai-security-acquisition-wave); [stackhawk](https://www.stackhawk.com/blog/best-ai-security-platforms/)
- Check Point agreed to acquire Lakera, announced 16 Sep 2025, reported ~$300M (estimate). — [decryptiondigest](https://www.decryptiondigest.com/blog/ai-guardrail-vendors-after-acquisition-lakera-prompt-security-aim-calypsoai)
- SentinelOne announced Prompt Security 5 Aug 2025, ~$180M cash and stock (one source; completion date less certain). — [appsecsanta](https://appsecsanta.com/prompt-security); [decryptiondigest](https://www.decryptiondigest.com/blog/ai-guardrail-vendors-after-acquisition-lakera-prompt-security-aim-calypsoai)
- Secondary list (treat as leads): CalypsoAI (F5), Aim Security (Cato Networks), Apex (Tenable), Securiti AI (Veeam), AllTrue.ai (Varonis), Acuvity (Proofpoint), Promptfoo (OpenAI, Mar 2026). — [aicompliance.ai](https://aicompliance.ai/prompts/ai-security-vendor-acquisitions); [devidevs](https://devidevs.com/blog/2026-03-19-ai-security-acquisition-wave)
- Harmonic Security: $50M Series B led by Crosspoint Capital, total $76M (announced 14 Oct, year likely 2025, not stated in snippet); Series A $17.5M Oct 2024. — [SecurityWeek](https://securityweek.com/harmonic-security-raises-50-million-for-workforce-ai-protection); [Dark Reading](https://www.darkreading.com/cybersecurity-operations/harmonic-security-raises-17-5m-zero-touch-data-protection)

### Inferences
- Buyers (CISOs) now get prompt DLP bundled into SASE/EDR they already pay for. A new entrant selling "block/redact" competes with a free checkbox. Routing to an open-weight model is not in those bundles yet.

### Gaps
- Deal prices are estimates from secondary sources; no primary press release fetched. No Gartner/Forrester quote found in this pass.

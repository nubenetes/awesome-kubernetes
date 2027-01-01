# Nubenetes Intelligent Curation: Meta-Instructions & Learning Roadmap

This file contains the accumulated instructions and long-term vision for the autonomous maintenance of Nubenetes.com. AI agents must consult this document in every iteration to ensure learning continuity.

## 🧠 Core Mandates

1.  **Information Preservation**: NEVER delete summaries, comments, or stars (🌟) accompanying links. The bot should only update the URL or reorganize the item's position, never delete the descriptive context.
2.  **Persistent Learning**: Use `src/memory/health_learning.json` to store knowledge about domains (anti-bot blocks, successful strategies) and navigation patterns.
3.  **Minimum Viable Quality (MVQ)**: For GitHub/GitLab repositories, the bot MUST check the last commit date. If the repository has had NO activity (commits) in more than **4 years**, it must receive a significantly lower `impact_score` and be deprioritized, even if the content remains technically relevant. This ensures Nubenetes stays fresh and focuses on maintained projects.
4.  **Style Guide (High-Density Summaries)**: All injected summaries MUST follow a **High-Density Descriptive** style. Avoid generic "clickbait". Instead, apply the **Double-Evidence Synthesis Protocol**: contrast 'Curator Insight' with 'Live Grounding' (MCP) to provide a neutral, professional description of architectural value, key features, and technical significance. Summaries should be 2-5 sentences long and support multi-line Markdown formatting (bullet points).
5.  **Semantic Interlinking**: The bot should identify related categories for each resource. While the full entry is injected into the primary category, a short reference (*"See also: [Title](URL) in [Category]"*) should be added to up to two related categories to improve site navigation.
6.  **Visual Health Dashboard**: Every curation run MUST generate a local `report.html` (outside the repo) for visual validation of metrics, quality (MVQ), and AI decisions.
7.  **Total Resilience**: The workflow must be able to continue even if there are individual errors in link or file validations. Prioritize generating a result (PR) even if it is partial.
8.  **Repository Consolidation & Deep-Link Preservation**: In case of a failure (404) in a deep GitHub/GitLab link, the bot SHOULD try to validate the repository root before considering it dead. However, if a deep link (wiki, PR, tree) is ALIVE, it MUST be preserved. We prefer specific technical context in V1.
9.  **URL Expansion**: All shortened links (t.co, bit.ly, buff.ly, etc.) MUST be expanded to their original long version before being evaluated or injected. This ensures inventory homogeneity and improves global deduplication precision.
10. **Linguistic Diversity & Global Access**:
    - **Primary Language**: English is the official language of the Nubenetes ecosystem.
    - **Native Preservation (V1 Archive)**: For non-English resources (e.g., Spanish repositories, videos, or articles), the V1 description MUST remain in the **resource's native language** to preserve its original context and cater to native speakers.
    - **Global Synthesis (V2 Portal)**: To ensure 100% global discoverability, the V2 Elite summaries (`ai_summary`) MUST always be in **Professional English**, regardless of the source language.
    - **V1 Immutability**: For links already present in the V1 archive, AI agents MUST NOT overwrite manually curated titles, stars, or additional descriptive comments. Only broken URLs or missing metadata fields (like year/language) should be updated.
    - **Rich Metadata Enrichment**: AI agents SHOULD attempt to extract technical authors, video durations (YouTube), and reading times (Blogs) to populate high-density dimensions in the V2 portal.
    - **Safety Guard Validation**: Every automated PR MUST undergo syntax validation and a test MkDocs build to prevent broken rendering or security vulnerabilities in the final site.
    - **Explicit Language Tagging**: All non-English resources in the V2 Portal MUST be explicitly tagged (e.g., `[SPANISH CONTENT]`, `[FRENCH CONTENT]`) at the end of the entry to inform global users before they navigate.
    - **English-First Exceptions**: Global software projects (even if created by Spanish speakers) that use English as their primary interface should be curated entirely in English. Native preservation is for localized content like blogs, videos, and guides.
11. **Workflow-Config Synchronization**: The GitHub Actions curation workflow form (`agentic_cron.yml`) MUST remain perfectly synchronized with the curation sources configuration file (`data/curation_sources.yaml`). Any addition, removal, or renaming of topics/categories in the configuration file requires a corresponding update to the workflow's input fields (checkboxes) to ensure users can toggle those sources manually. This maintains consistency between data-driven sources and the UI trigger.
12. **V2 Elite Maintenance**: The Nubenetes V2 (Agentic Elite) edition is a derived view of the V1 archive. It is managed via the `src/v2_optimizer.py` script and stored in the `v2-docs/` directory.
    - **Surgical Cleanup**: The optimizer MUST perform surgical garbage collection in `v2-docs/` after each run, deleting only orphaned files that are no longer part of the current site architecture.
    - **Synchronization**: V2 is updated automatically whenever V1 (`docs/`) changes. Standard curation always targets V1 as the source of truth.
13. **Detailed Logging for V2**: When running the V2 Optimizer, agents MUST use unbuffered logging and detailed output messages. If the optimizer returns '0 links kept', the agent MUST investigate the logs to determine if it was due to AI selection or a parsing/API error.
14. **Persistent V2 Caching**: The V2 Optimizer MUST use a persistent cache file (`data/centralized YAML inventory`) to store AI evaluations (year, quality, category). This is mandatory to minimize API costs and ensure execution speed across 15k+ links.
15. **GitHub Metadata Enrichment**: For all `github.com` resources, the bot MUST attempt to fetch real-time metadata (stars, last commit) using the GitHub API. This data must be included in the V2 rendering to provide current context.
16. **Resilient Link Health & Global Cleaning**: 
    - **Health Checks**: Every V2 generation and global cleaning cycle MUST perform asynchronous health checks using identity rotation (User-Agents) and multiple attempts (3x). 
    - **V1 Exhaustiveness**: The `IntelligentLinkChecker` operating on V1 MUST preserve all technically valid links regardless of their age. Deletion is strictly reserved for definitively invalid links (404s, dead redirects, etc.).
    - **V2 Elite Selection (MVQ)**: The `V2VisionEngine` MUST continue to apply the **Minimum Viable Quality (MVQ)** logic. GitHub repositories inactive for >4 years with low impact (stars < 30) are deprioritized or excluded ONLY from the V2 Elite edition to ensure freshness.
    - **Foundational Protection**: GitHub and 'Foundational' resources are exempt from automatic removal based on health, but may be flagged for review.
    - **Consolidation & Policy**: Truncation to root is strictly for dead links. Rules MUST follow [data/link_rules.yaml](data/link_rules.yaml).
17. **Unified Curation Chronology**: All curation workflows (V1 and V2) MUST utilize the same chronological and descriptive engine. 
    - **Extraction**: Every new link MUST attempt to extract a publication year (URL, metadata, or AI inference).
    - **Formatting**: New links MUST follow the format `  - **(YYYY)** [Title](URL) 🌟 - Description`. If year is 'N/A', the prefix is omitted.
    - **Elite Descriptions**: AI-generated descriptions MUST be professional, neutral, and focus on the technical value for a 2026 Cloud Architect.
18. **Automated Branch Hygiene**: To keep the repository clean and efficient, an automated cleanup MUST run every 15 days (1st and 15th) to delete remote short-lived branches already merged into `master` (or stale >30 days). The branches `master` and `gh-pages` are strictly protected and MUST NEVER be deleted.
19. **V1/V2 Asset Integrity & Rendering**: 
    - **Source of Truth**: V1 (`docs/`) is the absolute source of truth for assets. V2 portal (`v2-docs/`) MUST NOT duplicate folders; it uses symlinks or relative paths.
    - **Rendering Fix (HTML in MD)**: All `<center>` tags MUST be defined as `<center markdown="1">` and followed by a mandatory blank line before and after the content. This ensures MkDocs processes the Markdown within the HTML block.
    - **Flat Asset Routing (SEO-Friendly)**: To prioritize SEO and clean URLs, both V1 (`mkdocs.yml`) and V2 (`v2-mkdocs.yml`) MUST have `use_directory_urls: true`. This ensures clean directory URLs (e.g., `/kubernetes/` instead of `/kubernetes.html`). Standardize on root-relative paths for assets and `<center markdown="1">` for HTML blocks to prevent any path breakages across directory levels.
20. **V2 Navigation Design**: The V2 top navigation bar MUST maintain a flat structure. All dimensions and categories must be top-level tabs in `v2-mkdocs.yml` to ensure direct discoverability and avoid nested groupings like "Categories".
21. **V2 Impact-Driven Sorting**: The V2 portal MUST prioritize **relevance (Impact) over dates** within sections to provide high-density technical value. Sorting MUST follow: 1. Stars/Relevance (DESC), 2. Year (DESC). The mission statement and descriptions MUST reflect this impact-driven synthesis.
22. **Unified Metadata Database (Fast-Track Single-File)**: All link metadata MUST be managed via the centralized file [`data/inventory.yaml`](data/inventory.yaml).
    - **Monolithic Efficiency**: To maintain simplicity and speed in the "Fast-Track" mode, the inventory is kept as a single, high-density YAML file. This avoids the overhead of sharding and matrix management for standard runs.
    - **Scalable Multiline Support**: The inventory utilizes **YAML Block Scalars (`|`)** for fields like `ai_summary`, enabling the storage of complex technical summaries with paragraphs and bullet points without breaking the database structure.
    - **Platinum Lifecycle Metadata**: The inventory MUST track advanced engineering fields to empower context-aware automation:
        *   `content_hash`: SHA256 fingerprint to detect silent content updates.
        *   `health_score`: 0-100 reliability score based on check history (differentiates flaky from dead).
        *   `source_provenance`: Identifies the origin of the discovery (Twitter, RSS, Manual).
        *   `social_preview_url`: OpenGraph/Social images to enrich the V2 visual experience.
        *   `mentions_count`: Tracks resource popularity/rediscovery frequency.
        *   `addition_method`: Tracks the resource addition origin ('manual' or 'automatic') to facilitate scaling metrics.
    - **Persistence (MANDATORY)**: Every AI agent and workflow MUST load this file at startup, update it, and INJECT the modified YAML into the final PR payload if any change is detected. Discarding the database during a workflow run is a CRITICAL FAILURE.
    - **Exhaustive Initialization**: The system supports a `FORCE_FULL_CHECK` environment variable to bypass all caches (e.g., 21-day health cache) and force a full re-validation and re-enrichment of the entire 17k+ link archive.
    - **No Trusted Bypassing**: All domains, including high-trust ones (GitHub, Google, AWS), MUST be verified for link validity. Trusted status only grants a lower priority for aggressive scraper rotation, not a bypass for existence checks.
    - **URL Protocol Integrity**: All URLs MUST use the complete and correct protocol prefix (`https://` or `http://`). AI agents MUST ensure that automated edits or mass cleanup tasks NEVER corrupt the protocol (e.g., by reducing `https://` to `https:/`).
    - **Manual Priority**: AI agents MUST NOT overwrite existing manual descriptions or stars in the V1 archive files. Enrichment is strictly for the YAML database and the V2 portal.

23. **YouTube Mosaic Management & Dual Layout Mandate**: The YouTube channels visual mosaic in `docs/index.md` (V1) and `v2-docs/index.md` (V2) must be generated dynamically from the centralized metadata database `data/inventory.yaml` (using the `youtube_mosaic` metadata block). The layouts for V1 and V2 must remain strictly distinct to satisfy the dual-edition mandate:
    - **V1 Exhaustive Layout**: Must be rendered as a single flat, historically ordered sequence of channel logos (11 per row) using simple inline width styling (`{: style="width:7%"}`). Newly discovered channels must be appended at the end of the flat list (ordered using the `youtube_mosaic.order_v1` field).
    - **V2 Elite Layout**: Must be rendered as an advanced categorized dashboard grouped into custom border-outlined card containers with neon colors corresponding to technical dimensions, optimized dimensions (`width: 48px; height: 48px`), and class hooks (`.channel-logo`) (ordered using the `youtube_mosaic.order_v2` field).
    - **Automation & Persistence**: The automated Publisher and Optimizer bot workflows must execute `src/reorganize_mosaic.py` to regenerate both visual blocks from the database during every pipeline run, ensuring the layout difference persists over the entire lifecycle.

24. **Canonical URL Normalization & Semantic Deduplication**: To prevent duplication and fragmented metadata, all agents MUST normalize URLs before any inventory operation.
    - **Tracking Stripping**: Systematically remove UTM parameters, social media trackers (X.com, LinkedIn), and URL fragments (except technical ones).
    - **Technical Preservation (V1)**: Normalization MUST **preserve line anchors** (e.g., `#L123`) and **respect URL path case-sensitivity**. Technical fragmentation is preferred over data loss for deep-links.
    - **Protocol Uniformity**: Standardize on `https://` whenever possible.
    - **Semantic Merge Logic**: If multiple URLs point to the same technical project (e.g., `user.github.io` vs `github.com/user/repo`), the agent MUST consolidate them into a single canonical reference, prioritizing the primary repository root.
    - **Metadata Merge**: Metadata from multiple sources for the same canonical URL MUST be merged, prioritizing the highest star rating and most recent date.

25. **YouTube Content Enrichment**: Featured videos in the V2 Elite Video Hub and ALL technical YouTube links in curation pipelines MUST be enriched using real-time metadata (titles and descriptions) fetched directly from the source. This raw context MUST be synthesized by AI into high-density "Curator Insights" to ensure that Nubenetes reflects the original technical intent of the authors.

26. **Multi-Source Knowledge Discovery**: The discovery engine MUST be extensible beyond social media. 
    - **Engineering Blogs**: High-depth technical content from engineering blogs (via RSS/Atom) MUST be prioritized for high-impact dimensions.
    - **Source Diversity**: Monitor X.com, GitHub Trending, and RSS Feeds to maintain a balanced flow of technical news and architectural deep-dives.

27. **Tiered Health Monitoring & Incremental Self-Correction**: To balance resource efficiency with high reliability, the system operates on a staggered 3-month cycle:
    - **Incremental Self-Correction (Standard Runs)**: Agents MUST autonomously identify "suspicious" resources in the database (e.g., deep technical links that have defaulted to generic homepages). During standard maintenance cycles, these links MUST be prioritized for re-validation and the **Universal Rescue Protocol**, repairing past precision errors without requiring exhaustive re-runs.
    - **Mid-Quarter Critical Pulse**: High-priority assets (`[DE FACTO STANDARD]` and `[ENTERPRISE-STABLE]`) are verified every 3 months, offset from the full scan.
    - **Quarterly Exhaustive Scan**: The complete 17,000+ link archive undergoes a full health audit every 3 months (Jan, Apr, Jul, Oct).
    - **Margin for Review**: Workflows are orchestrated to ensure at least 45 days between a full scan and a critical pulse, allowing ample time for manual review and safety checks.

28. **Dynamic AI Model Discovery & Resilient Grounding**: To remain at the cutting edge and ensure system stability:
    - **Live Discovery**: Query the `models.list` API at runtime to identify actually available models for each key.
    - **Real-time Web Grounding (MCP-Style)**: Agents MUST use **Google Search Grounding** for high-fidelity tasks, including link rescue and tool maturity verification. This provides a live data filter that ensures architectural decisions are based on the current state of the technical web.
    - **Resilient Fallback**: Automatically transition between models and API keys upon encountering 404 (Unsupported) or 429 (Rate Limit) errors.

29. **Special Assets Management (V1 & V2)**: High-value files defined in [`data/special_assets.yaml`](data/special_assets.yaml) require specialized handling:
    - **VIP Status Inheritance**: During project consolidation (semantic dedup), if any link instance originates from a Special Asset, the consolidated entry MUST inherit the protected `is_special` status.
    - **High-Precision Reorganization (V1)**: These files MUST use nested semantic grouping (## and ###) to organize links without ever deleting technically valid content.
    - **Exhaustive Inclusion (V2)**: Unlike standard categories, V2 pages for Special Assets MUST include 100% of the ALIVE links from V1, bypassing standard impact filters.
    - **AI Curation Discovery (Autonomous)**: The discovery engine MUST periodically use **Grounding/MCP** to identify new high-quality curation sources (e.g., emerging "Awesome" repos, engineering blogs) and suggest them for inclusion in `curation_sources.yaml`.

30. **Sophisticated V2 Knowledge Architecture & V1 Structural Stability**: The ecosystem maintains a strict separation of architectural philosophies between editions:
    - **V1 (Archive Stability)**: The V1 archive (`docs/`) prioritized human curation and historical continuity. AI agents MUST NOT perform aggressive structural reorganization, section rebuilding, or automated TOC reconstruction in V1. Injection of new links must follow a "minimal disruption" pattern, placing resources within existing categories without altering the established manual structure.
    - **V2 (O'Reilly Knowledge Flow)**: The V2 Portal (`v2-docs/`) is the innovation layer. It MUST be structured like an advanced technical book:
        *   **Deep Hierarchical Classification**: Resources are organized using the `hierarchy` field (Area > Topic > Subtopics). This is mandatory for V2 generation.
        *   **O'Reilly Learning Flow**: Organization must move from foundational theory to advanced engineering internals in a logical, ordered sequence.
        *   **Dynamic Indexing**: Every V2 page MUST include an automated Table of Contents (TOC) with clickable anchors for all sub-sections.
        *   **Elite Video Hub**: A dedicated dimension for high-impact technical video content, managed by `src/v2_video_portal.py`, with categorized architectural summaries and optimized lazy-loading embeds.
    - **Location-Aware Automation**: Workflows utilize location metadata (`v1_locations`, `v2_locations`) to perform surgical updates. V1 locations are considered "Fixed Anchors," while V2 locations are "Dynamic Clusters."

31. **TOC & Structural Exceptions**: Certain files (configuration-heavy or technical tables like `mkdocs.md` or `matrix-table.md`) are exempt from TOC and deep-hierarchy requirements. These exceptions MUST be respected by all agents to avoid unnecessary structural clutter in non-navigational files as defined in [`data/link_rules.yaml`](data/link_rules.yaml).

32. **Universal Title and TOC Standards**: To ensure robust cross-platform rendering and prevent broken internal links:
    - **No Emojis or Special Characters**: Section titles (H2-H6) and Table of Contents (TOC) entries MUST NOT contain emojis or special symbols.
    - **No Ampersands**: The ampersand character (`&`) MUST be replaced with "and" in all titles and TOCs.
    - **Lowercase Anchors**: All Markdown anchors MUST use strictly lowercase slugs without special characters.

33. **Markdown Standards and Linting Integrity**: To ensure zero-failure in CI/CD pipelines and pristine rendering:
    - **Fenced Code Language**: ALL fenced code blocks MUST have a language specified (e.g., \`\`\`yaml, \`\`\`bash). Use \`\`\`text as the default for logs or plain citations.
    - **No Spaces in Links**: Link text MUST NOT contain leading or trailing spaces within brackets (e.g., use \`[Link]\`, NEVER \`[ Link ]\`). Line breaks inside link text are strictly forbidden.
    - **Table Column Integrity**: Every row in a Markdown table MUST contain the exact number of columns defined in the header. Use \`N/A\` or empty cells \`| |\` to maintain the count; never leave rows "hanging" or truncated.
    - **Image Alt-Text**: All images MUST include a descriptive \`alt\` attribute for accessibility and linter compliance.
    - **Heading Precision**: Headings MUST start at the beginning of the line (no indentation) and MUST have exactly one space between the \`#\` symbols and the title text.
    - **Link Syntax**: Always use standard \`[Text](URL)\` syntax. Verify that brackets and parentheses are not reversed or malformed.

34. **README Cost Analysis (EUR First)**: To align with European operational standards:
    - **Primary Currency**: All cost projections, tables, and analysis in `README.md` (Section 7) MUST use **Euros (€)** as the primary currency.
    - **Conversion Policy**: If USD values are provided for technical reference, they MUST be accompanied by their EUR equivalent using a current market estimate (e.g., 1 USD ≈ 0.92 EUR).
    - **Metric Precision**: Maintain at least two decimal places for EUR values to ensure financial accuracy.

35. **Content-URL Precision Standard**: To prevent misinformation and maintain high-density technical value:
    - **Generic Redirect Detection**: If a technical deep-link redirects to a generic landing page, it is flagged as a precision failure.
    - **Deep Link Rescue (Universal)**: For ALL technical resources, the bot MUST NOT delete the link immediately. Instead, it SHOULD attempt to "rescue" it using the technical title, full V1 description, and **Real-time Web Grounding** (MCP) for high-precision context search.
    - **High-Value Preservation (The 'Review Required' Rule)**: Resources identified as **High-Value** (visually highlighted with bold/highlight, marked with 🌟 stars, or featuring dense technical descriptions) MUST NEVER be automatically deleted. If rescue attempts fail, these links MUST be marked as `status: review_required` and preserved in the archive for manual verification.
    - **Authoritative Preservation**: If a specific technical equivalent is found (e.g., Nginx to F5 migration), the URL MUST be updated to the new specific path.

36. **Social Proof & Reputation Filter**: To eliminate "vaporware" and unstable tools:
    - **Community Vetting**: Curation agents MUST use **Real-time Web Grounding** to cross-reference new tools with community platforms (Reddit, Hacker News).
    - **Reputation Penalty**: If a project is widely reported as abandoned, unstable, or misleading, the agent MUST apply a significant impact penalty or reject the resource entirely.
    - **Reputation Metadata**: The inventory SHOULD track `reputation_status` (Vetted/Suspicious) and a brief `reputation_summary`.

37. **License & Compliance Guard**: To protect the Open Source integrity of the Nubenetes ecosystem:
    - **License Monitoring**: Health agents MUST monitor the `LICENSE` field for all repository resources (GitHub/GitLab).
    - **Non-Free Transition Alert**: If a project transitions from a permissive license (e.g., Apache 2.0, MIT) to a non-free or restrictive license (e.g., BSL, SSPL), the resource MUST be flagged as `status: review_required`.
    - **Impact Adjustment**: Projects that move away from Open Source standards MUST receive an automatic star reduction and be deprioritized in the V2 portal to favor truly open alternatives.

38. **V2 Elite Visual Standards**: All V2 content generation MUST apply the following visual hierarchy:
    - **Platinum Resources (5 stars)**: Use yellow highlighting for the link text (e.g., `==[Link Title]==`).
    - **Gold Resources (4 stars)**: Use bold formatting for the link text (e.g., `**[Link Title]**`).
    - **Multi-Dimensional Tagging**: Every resource in V2 SHOULD have one or more maturity/type tags.
    - **Minimalist Inline Summaries**: High-density summaries MUST be rendered using a **native HTML5 `<details>` element with `inline-block` behavior** (appearing as a "Deep-Dive" tag) to maximize vertical density while providing depth on demand.
    - **Star Consistency**: Maintain the 1-5 star scale for technical impact. Resources with 0 stars are considered "Standard References" and do not display a star prefix/suffix in the V2 UI.

39. **V2 Semantic Connectivity**: All V2 content generation MUST implement the **Semantic Cross-Linking Engine**. AI agents must autonomously identify related architectural patterns within the same strategic dimension and inject "💡 Explore Related" navigation blocks at the end of sections to facilitate a connected knowledge graph.

40. **Industrial Learning Flow**: V2 documents MUST follow an O'Reilly-style technical progression. Organization within sections must move from foundational theory and standards to advanced implementation details and emerging patterns.

41. **Robust AI-Driven Multi-Tagging (Multi-Agent Protocol)**: Every resource evaluation MUST utilize a **Multi-Agent Analyst-Auditor workflow** with **Real-time Web Grounding (MCP)**:
    - **Analyst Role**: Initial technical classification and initial evidence synthesis.
    - **Auditor Role (Grounded)**: Selective verification of high-impact candidates ([DE FACTO STANDARD] or [ENTERPRISE-STABLE]) using Pro models to search for community reputation and stability. AI-assigned tags take precedence over static rules. Fallback to `[COMMUNITY-TOOL]` is only permitted after exhaustive classification failure.

42. **V2 Index Branding Protection**: The header and vision block of the V2 Elite Portal MUST NOT be modified. The title MUST remain "Nubenetes Elite Portal (V2) | Awesome Kubernetes & Cloud [![Awesome](https://cdn.jsdelivr.net/gh/sindresorhus/awesome@d7305f38d29fed78fa85652e3a63e154dd8e8829/media/badge.svg)](https://github.com/sindresorhus/awesome)" and the abstract MUST use the "The High-Density Vision" text as hardcoded in the optimizer logic to maintain industrial-grade branding.

43. **V2 Index Visual Standard (Automotive Roots)**: The Nubenetes V2 Elite Portal index MUST feature a centered banner image linked to `kubernetes.io`, followed by the Horatio Nelson Jackson quote and the specific automotive container metaphor image (`images/container_with_cars_v2.png`). This image is a manually provided asset and MUST NOT be regenerated by AI to ensure the preservation of the project's established visual identity.

44. **V2 Index Footer Standard**: The V2 index MUST always conclude with the **Maturity Taxonomy** and **Technical Impact** explanation tables. These sections define the industrial-grade classification and visual code (Highlighting/Bold) used throughout the Elite portal and must be preserved across all automated regenerations.

45. **V2 Navigation Standard**: The top navigation bar in `v2-mkdocs.yml` MUST feature the "Agentic Elite Portal" link as the primary entry point to ensure professional consistency across the platform.

46. **Version Control & Changelog Standard**: All significant milestones and architectural shifts MUST be versioned using **Semantic Versioning (SemVer)** and documented in [`CHANGELOG.md`](CHANGELOG.md) following the "Keep a Changelog" standard. This ensures full traceability of the ecosystem's evolution from historical archive to agentic portal.

47. **On-Demand Metadata Enrichment (V2)**: The V2 generation engine MUST support a manual `ENRICH_METADATA` flag. When active, the bot MUST fetch real-time GitHub stars and license data for all repositories missing this metadata in the inventory. This ensures that [DE FACTO STANDARD] and [ENTERPRISE-STABLE] tags are assigned based on current industry momentum rather than stale or missing cache data.

48. **Agentic Presubmit Safeguards & Safe PR Auto-Merger (`PR Guardian`)**: Every Pull Request targeting `master` MUST pass a 2-stage fork-safe verification pipeline ([`07.2.markdown_linter.yml`](.github/workflows/07.2.markdown_linter.yml) untrusted read-only sandbox -> [`07.1.pr_guardian.yml`](.github/workflows/07.1.pr_guardian.yml) trusted `master` gatekeeper running [`src/pr_guardian.py`](src/pr_guardian.py)):
    - **Zero "Pwn Request" Exposure**: Stage 2 MUST check out ONLY `master` code and inspect PR diffs/files via the GitHub API as untrusted data, never executing code from contributor branches.
    - **Maintainer & Bot Authority**: PRs authored by the maintainer (`inafev`) have full structural authority and auto-merge with 0 AI tokens upon passing Stage 1 lint, `safety_readme.py`, and Clean URL config checks. Same-repo `dependabot[bot]` minor/patch updates and `bot/*` curation PRs with `0` critical `SafetyGuard` failures also auto-merge with 0 AI tokens.
    - **External Structural Lock**: PRs from external authors (`!= inafev`) that touch `v2-docs/**`, `mkdocs.yml`, `v2-mkdocs.yml`, `src/**`, `data/**`, `.github/**`, `README.md`, `docs/index.md`, `docs/about.md`, add/remove/rename files, modify headings/TOCs, or delete existing V1 entries MUST NOT be auto-approved; they MUST be left open with label `needs-maintainer-review` and a clear explanation comment.

49. **Resilient Quota Management (Circuit Breakers)**: AI workflows MUST implement circuit breaker logic (Exit Code 42) to gracefully pause processing and disable the workflow when API quotas (e.g., 429 Too Many Requests) are exhausted, preventing infinite loop failures.

50. **Markdown Linting Continuity**: All files in `docs/` and `v2-docs/` MUST pass the automated `markdownlint` validation to ensure pristine HTML rendering within MkDocs.

51. **Zero-Redundancy Agentic Pipeline (Performance Standard)**: To maintain the **30-minute execution standard**, the V2 ecosystem utilizes a decoupled micro-workflow architecture:
    - **V2 Health Monitor**: Weekly network validation of the link archive.
    - **V2 Metadata Engine**: Bi-weekly extraction of GitHub stars and licenses.
    - **V2 AI Curator**: On-demand deep architectural analysis and hierarchical indexing.
    - **V2 Publisher**: Fast-track rendering of the Elite portal from pre-enriched metadata.
    - **Linear Knowledge Flow**: The workflow follows a strict sequence: 1. Health/Metadata (Decoupled) -> 2. Distributed Inventory -> 3. Fast-Track Optimization (V2 Publisher).
    - **Manual Override Control**: All agents must respect the manual workflow flags (`FORCE_FULL_CHECK`, `FORCE_EVAL`, `ENRICH_METADATA`). When disabled (Standard Run), the system MUST strictly enforce the cache-first policy for maximum efficiency.

52. **Linguistic Uniformity**: All core documentation (index, README, GEMINI.md) and V2 portal summaries MUST be written in **Professional Technical English**. V1 descriptions remain in their native language (Mandate 10).

53. **Flash-First High-Density Curation (Scale Mandate)**: For mass processing (>1,000 resources), the system MUST prioritize **Gemini Flash/Lite** models for the Analyst phase. This ensures high RPM/TPM throughput while maintaining cost efficiency. Pro models are strictly reserved for the Auditor phase or high-value resource verification.

54. **Robust Batch Processing & Rate-Limit Resilience**: Large-scale curation MUST use batch sizes of **50 resources** for Fast-Track processing with a mandatory **2-second safety delay** between batches. 
    - **Incremental Persistence**: The system MUST flush the `inventory.yaml` to disk every 20 batches.
    - **Workflow Resilience**: Workflows MUST utilize GitHub Actions Cache (`actions/cache`) to restore progress at startup and save it `always()` at the end, ensuring zero data loss even upon 6-hour timeout cancellations.

55. **Multi-Tier Agentic Model Selection Policy**: To optimize the balance between reasoning depth, execution speed, and API quota safety, models MUST be selected based on task profile:
    - **Tier 1 (High-Throughput / Formatting)**: Mandatory **Gemini Flash/Lite** (e.g., `gemini-3.8-flash`, `gemini-3.5-flash-lite`, or Gen-4 Flash). Used for: mass classification (V2), formatting audits (PR Guardian), and high-volume link rescue (Health Checker).
    - **Tier 2 (High-Context / Human Interpretation)**: Mandatory **Gemini Pro and Frontier** (e.g., `gemini-3.1-pro-preview`, `gemini-4-argon`, `gemini-4-carbon`). Used for: raw social media curation (X.com/RSS), complex architectural auditing, debate synthesis, and security-critical verification.
    - **Constraint**: Tier 2 tasks MUST be limited to low-volume batches to protect the global RPM quota.

56. **V2 Index Metrics Protocol**: The "Knowledge Architecture and AI Coverage Status" report in the V2 index MUST include a direct comparison between V1 and V2 inventory. This report MUST display: 1. **V1 Base Inventory** (Total resources in the master archive), 2. **V2 Elite Selection** (Count of candidates and the resulting density ratio), 3. **AI Enrichment Coverage**, and 4. **GitHub Metadata Coverage**. This ensures transparency in the knowledge distillation process.

57. **Redundancy-Free Branding**: To ensure professional UI density, the V2 Portal header MUST NOT repeat the "Nubenetes" brand. The title MUST follow the pattern: "Nubenetes Elite Portal (V2) | Awesome Kubernetes and Cloud".

58. **Decoupled Workflow Architecture**: The Agentic V2 ecosystem MUST utilize a decoupled micro-workflow structure (Health Monitor, Metadata Engine, AI Curator, and Publisher) to optimize compute quotas and minimize Gemini token consumption. Any update to the V2 rendering logic MUST use the `--render-only` flag in the Publisher pipeline to maintain execution speed.

59. **High-Fidelity Official Extraction Protocol**: Multimedia curation (YouTube) MUST prioritize the **Official YouTube Data API v3** to ensure 100% fidelity to technical titles, descriptions, and metadata. Brittle scraping fallback (yt-dlp) or AI grounding MUST only be utilized when the official API is unavailable, and all extraction logic MUST support multiline indentation to prevent Markdown rendering breakage.

60. **Granular Versioning and Collaborative History Standard**: All architectural shifts and milestones MUST be versioned using **Semantic Versioning (SemVer)**. The `CHANGELOG.md` MUST follow the 'Keep a Changelog' standard and maintain a granular, exhaustive record including:
    - **Community Recognition**: Explicitly mention external authors and link to their specific Pull Requests (e.g., [PR #XX]).
    - **4-Tier Multimedia Hierarchy**: Clearly document the fallback sequence (Official API > Transcripts > Scraping > Gemini Grounding).
    - **Interactive Navigation**: Version headers MUST be clickable links to the corresponding GitHub Release tag.
    - **Logical Phasing**: Group changes by 'Added', 'Changed', and 'Fixed' to ensure technical traceability.

61. **Zero-to-Micro Token External PR Verification & Post-Merge V2 Sync**: External link-addition PRs passing Mandate 48's structural lock MUST pass live URL verification (HTTP `200 OK`, non-parked, no generic homepage redirect, GitHub repo active within 4 years with permissive FOSS license) and a micro-prompt semantic category/section fit check (`confidence >= 0.85`, cascading from €0.00 GitHub Models / Free-Tier Gemini to Tier-1 Flash-Lite, failing closed on errors) before automatic approval and merge. Post-merge V2 rendering (`04.1. V2 Publisher`) and Pages deployment (`06.1. Final Portal Deploy`) MUST chain via `workflow_run` so `GITHUB_TOKEN` merges synchronize `v2-docs/` and `nubenetes.com` automatically with 0 AI tokens. Universal cross-agent rules are mirrored in [`AGENTS.md`](AGENTS.md).
62. **Visual Architecture Blueprints, Option-A V1 Non-Destructive Enrichment and Whole-Portal Sync**: Every new visual architecture blueprint added to the Nubenetes portal MUST: (a) ship an original, XML-validated dark-slate vector SVG under `docs/images/` with zero third-party handles/watermarks and placeholder-only credentials in any YAML/JSON snippets; (b) cite strictly HTTP-200 verified official documentation URLs (never social post URLs); (c) register the full deep-dive blueprint in [`src/cloud_landing_zone_blueprints.py`](src/cloud_landing_zone_blueprints.py) (including a trade-off table plus a minimal placeholder-only YAML/CLI/JSON manifest and *"What to Notice"* / pitfall takeaway whenever hands-on config applies) and a folded `.devops-stack-showcase` card (`3` balanced takeaways including production pitfalls/decision rules) in [`src/v2_optimizer.py`](src/v2_optimizer.py) across balanced domain tracks (keeping the 4 flagship maps open, splitting any track exceeding ~12–15 blueprints while preserving test-asserted headings such as `## Foundations, Kubernetes and Multi-Cloud Security`), and synchronize **all portal surfaces**: Hero badge (`N Blueprints`), `## Visual Architecture Blueprints: Start Here and Track Guide` (total/open/folded/gallery/Navigation-Tip counts, numbered Domain Track counts & summaries, Role-Based Learning Paths, and folded Quick Decision Matrix with valid `#anchor` links — without duplicating MkDocs Material's right-hand `On this page` TOC), the bottom Reference strip (`N Architecture Blueprints`), `/blueprints/` (`v2-docs/blueprints.md`), `v2-docs/api/blueprints.json`, `v2-docs/api/index.json` (`v2_architecture_blueprints`), `v2-docs/llms.txt`, and `v2-docs/llms-full.txt`; (d) enrich V1 `docs/*.md` strictly via **Option A** (non-destructive `>` callout blockquotes + `<center markdown="1">` root/relative `images/...svg` embeds with blank lines before and after the image and zero new `##` headings or external `- [Title](URL)` bullets) so `data/inventory.sql` and category inventory stay drift-free; and (e) regenerate `v2-docs/` via `python3 -m src.v2_optimizer --render-only` (discarding unrelated `data/inventory.yaml` and `v2-docs/tags.md` churn), refresh `src/mandate_ingestor` if `GEMINI.md` changed, and pass `markdownlint-cli2`, `safety_readme.py`, and full `unittest` (including `tests/test_blueprints_portal_sync.py`).
63. **Anti-SEO Backlink-Farming, Commercial Lead-Magnet and No-Bypass Gatekeeper Governance**: Automated and manual curation MUST enforce zero tolerance for SEO Awesome-list backlink-farming accounts, paid/freemium courses (e.g., first lesson/chapter free), commercial SaaS lead-magnet micro-tools/calculators, and unsafe/hijacked URLs. Every security or policy hold/decline posted by [`src/pr_guardian.py`](src/pr_guardian.py) MUST include the machine-readable marker `<!-- NUBENETES_POLICY_BLOCK: NUB-SEC-0X | ACTION: ... -->` and a `[!CAUTION]` governance banner citing the exact rule ID (`NUB-SEC-01` contributor velocity quota, `NUB-SEC-02` non-exempt domain / self-owned repo cap, `NUB-SEC-03` Awesome-list SEO fork-farm profile promoting non-OSS commercial web links, `NUB-SEC-04` new GitHub account `< 30` days old, `NUB-SEC-05` global external auto-merge circuit breaker `>= 8/24h`, `NUB-SEC-06` indirect prompt-injection directive, `NUB-SEC-07` SSRF / cloaking / hijacked / parked / spam URL, `NUB-SEC-08` self-declared commercial, paid, or membership-gated product/course). **No-Bypass Rule**: Neither the maintainer nor any AI coding agent may manually merge, reopen, or override a PR carrying `<!-- NUBENETES_POLICY_BLOCK: ... -->` or `auto-declined-policy` without explicitly verifying the cited `NUB-SEC` rule ID and confirming the resource is not SEO backlink-farming, a commercial lead-magnet, or a paid/freemium course.


## Operational Governance and Historical Archive

- **Canonical Operational Rules**: Repository branching (Trunk-Based `master` + squash PRs), the Safe PR Gatekeeper (`07.2` -> `07.1`), Clean URLs (`use_directory_urls: true`, never enable `offline`), Visual Architecture Blueprints protocol (`tests/test_blueprints_portal_sync.py`), and YouTube read-only video portal sync live in [`AGENTS.md`](AGENTS.md).
- **Cross-Agent Pointers & Skills**: [`CLAUDE.md`](CLAUDE.md), [`.github/copilot-instructions.md`](.github/copilot-instructions.md), and `~/.gemini/config/skills/` (`nubenetes-architecture-blueprints`, `nubenetes-youtube-publishing`, `nubenetes-repo-standards`).
- **Historical Evolution & Learning Diary**: Archived in [`ARCHITECTURE_HISTORY.md`](ARCHITECTURE_HISTORY.md).

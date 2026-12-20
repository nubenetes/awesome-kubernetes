// Nubenetes V2 — in-page multi-filter, client-side sort, URL state & lazy video widget.
//
// IMPORTANT: The V2 theme enables `navigation.instant` (SPA-style page swaps),
// so `DOMContentLoaded` fires only on the very first load. We drive
// initialization through Material's `document$` observable, falling back to
// `DOMContentLoaded` when unavailable.

(function () {
    "use strict";

    function matchesSearchTokens(haystack, rawQuery) {
        if (!rawQuery) return true;
        const tokens = rawQuery.split(/\s+/).filter(Boolean);
        if (tokens.length === 0) return true;
        return tokens.every(tok => haystack.includes(tok));
    }

    function extractYear(itemEl, textLower) {
        if (itemEl && itemEl.tagName === "LI") {
            const strong = itemEl.querySelector("strong");
            if (strong) {
                const sm = (strong.textContent || "").trim().match(/^\((\d{4})\)$/);
                if (sm) return parseInt(sm[1], 10);
            }
        }
        const parenMatch = textLower.match(/\((20\d{2}|19\d{2})\)/);
        if (parenMatch) return parseInt(parenMatch[1], 10);
        if (itemEl && itemEl.tagName === "DETAILS") {
            const bareMatch = textLower.match(/\b(202\d|201\d)\b/);
            if (bareMatch) return parseInt(bareMatch[1], 10);
        }
        return 0;
    }

    function extractGitHubStars(li) {
        const tags = li.querySelectorAll(".md-tag");
        for (const tag of tags) {
            const m = (tag.textContent || "").match(/⭐\s*([\d,.]+)\s*([kKmM])?/);
            if (!m) continue;
            const rawNum = m[1].replace(/,/g, "");
            let val = parseFloat(rawNum);
            if (!Number.isFinite(val)) continue;
            const suffix = (m[2] || "").toLowerCase();
            if (suffix === "k") val *= 1000;
            else if (suffix === "m") val *= 1000000;
            return Math.round(val);
        }
        return -1;
    }

    function extractDurationSeconds(summaryText) {
        const m = (summaryText || "").match(/\((\d+):(\d{2})(?::(\d{2}))?\)/);
        if (!m) return -1;
        if (m[3] !== undefined) {
            return parseInt(m[1], 10) * 3600 + parseInt(m[2], 10) * 60 + parseInt(m[3], 10);
        }
        return parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
    }

    function extractImpactStars(text) {
        const matches = (text || "").match(/🌟/g);
        return matches ? matches.length : 0;
    }

    function getSectionHeadingText(el) {
        const contentRoot = el.closest(".md-content__inner");
        let node = el;
        while (node && node !== contentRoot) {
            let prev = node.previousElementSibling;
            while (prev) {
                if (/^H[2-4]$/.test(prev.tagName)) {
                    const clone = prev.cloneNode(true);
                    if (clone.querySelectorAll) {
                        clone.querySelectorAll(".headerlink").forEach(a => a.remove());
                    }
                    return (clone.textContent || "").replace(/\s+/g, " ").trim();
                }
                prev = prev.previousElementSibling;
            }
            node = node.parentElement;
        }
        return "";
    }

    function setupToolbarRovingTabindex(toolbarEl) {
        if (!toolbarEl) return;
        const hasFocusGroup = typeof HTMLElement !== "undefined" &&
            HTMLElement.prototype &&
            ("focusGroup" in HTMLElement.prototype);
        if (hasFocusGroup) return;

        const items = Array.from(toolbarEl.querySelectorAll("button"));
        if (items.length === 0) return;

        const activeBtn = items.find(b => b.getAttribute("aria-pressed") === "true") || items[0];
        items.forEach(b => {
            b.tabIndex = b === activeBtn ? 0 : -1;
        });

        toolbarEl.addEventListener("focusin", function (e) {
            const target = e.target;
            if (items.includes(target)) {
                items.forEach(b => {
                    b.tabIndex = b === target ? 0 : -1;
                });
            }
        });

        toolbarEl.addEventListener("keydown", function (e) {
            const currentIdx = items.indexOf(document.activeElement);
            if (currentIdx === -1) return;

            const vertical = toolbarEl.getAttribute("aria-orientation") === "vertical";
            let rtl = false;
            try {
                rtl = window.getComputedStyle(toolbarEl).direction === "rtl";
            } catch (_) {
                rtl = false;
            }
            const steps = vertical
                ? { ArrowDown: 1, ArrowUp: -1 }
                : { ArrowRight: rtl ? -1 : 1, ArrowLeft: rtl ? 1 : -1 };

            let nextIdx = -1;
            if (Object.prototype.hasOwnProperty.call(steps, e.key)) {
                nextIdx = (currentIdx + steps[e.key] + items.length) % items.length;
            } else if (e.key === "Home") {
                nextIdx = 0;
            } else if (e.key === "End") {
                nextIdx = items.length - 1;
            } else {
                return;
            }

            e.preventDefault();
            const nextBtn = items[nextIdx];
            items.forEach(b => {
                b.tabIndex = b === nextBtn ? 0 : -1;
            });
            nextBtn.focus();
        });
    }

    function escapeHtml(str) {
        return String(str)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
    }

    function initFilterWidget() {
        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;

        // Guard against double-injection (document$ can emit more than once).
        if (contentArea.querySelector(".v2-filter-container")) return;

        // Only inject where there are resources to filter.
        const listItems = Array.from(contentArea.querySelectorAll("ul > li"));
        const detailsItems = Array.from(contentArea.querySelectorAll("details.note"));
        if (listItems.length === 0 && detailsItems.length === 0) return;

        // Skip on curated landing/index pages where the widget adds no value.
        const h1 = contentArea.querySelector("h1");
        if (h1 && (
            h1.textContent.includes("Nubenetes Elite Portal (V2)") ||
            h1.textContent.includes("Agentic Video Hub") ||
            h1.textContent.includes("Technical Tags Index") ||
            h1.textContent.includes("Intelligence Digest") ||
            h1.textContent.includes("Topic Map") ||
            h1.textContent.includes("Methodology") ||
            h1.textContent.includes("Visual Architecture Blueprints")
        )) {
            return;
        }

        const pathname = (window.location && window.location.pathname) ? window.location.pathname : "";
        const isVideoPage = detailsItems.length > 0 && (listItems.length === 0 || pathname.includes("/videos/"));

        const currentYear = new Date().getFullYear();
        const freshMinYear = currentYear - 1;
        const freshLabel = `Fresh (${freshMinYear}–${currentYear})`;
        const legacyMaxYear = currentYear - 5;

        // Collect filter targets (resource <li> and details.note blocks) with metadata for sort/filter.
        const targets = [];
        const sortableLists = new Map();
        const sortableVideoGroups = [];
        let originalIndex = 0;

        if (!isVideoPage) {
            listItems.forEach(item => {
                const anchor = item.querySelector("a[href]");
                if (!anchor) return;
                const textRaw = item.textContent || "";
                const textLower = textRaw.toLowerCase();
                const tagsUpper = Array.from(item.querySelectorAll(".md-tag")).map(t => (t.textContent || "").toUpperCase());
                const hrefLower = (anchor.getAttribute("href") || "").toLowerCase();
                const year = extractYear(item, textLower);
                const ghStars = extractGitHubStars(item);
                const impactStars = extractImpactStars(textRaw);
                const idx = originalIndex++;
                const isCncfActive = tagsUpper.some(t => t.includes("CNCF GRADUATED") || t.includes("CNCF INCUBATING"));
                const isLegacy = tagsUpper.some(t => t.includes("LEGACY")) || Boolean(item.closest("details.archive")) || (year > 0 && year <= legacyMaxYear && !isCncfActive);
                const sectionTitle = getSectionHeadingText(item);

                const meta = {
                    element: item,
                    type: "li",
                    text: textLower,
                    href: hrefLower,
                    tags: tagsUpper,
                    isGitHub: hrefLower.includes("github.com/"),
                    year,
                    ghStars,
                    impactStars,
                    isLegacy,
                    sectionTitle,
                    originalIndex: idx
                };
                targets.push(meta);

                const parentUl = item.parentElement;
                if (parentUl && parentUl.tagName === "UL") {
                    if (!sortableLists.has(parentUl)) sortableLists.set(parentUl, []);
                    sortableLists.get(parentUl).push(meta);
                }
            });
        }

        const videoGroupMap = new Map();
        detailsItems.forEach(detail => {
            const summary = detail.querySelector("summary");
            const summaryText = summary ? (summary.textContent || "").trim() : "";
            const textRaw = detail.textContent || "";
            const textLower = textRaw.toLowerCase();
            const year = extractYear(detail, textLower);
            const prev = detail.previousElementSibling;
            const anchorEl = (prev && prev.classList && prev.classList.contains("v2-video-anchor")) ? prev : null;
            const lazyEl = detail.querySelector(".video-lazy-container");
            const videoId = lazyEl ? (lazyEl.getAttribute("data-video-id") || "") : "";
            const isPlaylist = videoId.startsWith("playlist-");
            const isNubenetes = summaryText.includes("⭐ Nubenetes") || textLower.includes("@nubenetes") || isPlaylist;
            const isSpanish = /\[SPANISH\b/i.test(textLower) || summaryText.includes("[ES]");
            const isPodcast = /\bpodcast\b/i.test(summaryText) || /\bdeep dive podcast\b/i.test(textLower);
            const durationSec = extractDurationSeconds(summaryText);
            const isShort = /\bshort\b|\[s\d{2}\//i.test(summaryText) || (durationSec > 0 && durationSec <= 180);
            const isDeepDive = !isPlaylist && !isPodcast && !isShort;
            const sectionTitle = getSectionHeadingText(anchorEl || detail);

            const meta = {
                element: detail,
                anchorEl,
                type: "details",
                text: textLower,
                href: "",
                tags: summaryText ? [summaryText.toUpperCase()] : [],
                isGitHub: textLower.includes("github.com"),
                year,
                ghStars: -1,
                impactStars: extractImpactStars(summaryText),
                isLegacy: year > 0 && year <= legacyMaxYear,
                isPlaylist,
                isNubenetes,
                isSpanish,
                isPodcast,
                isShort,
                isDeepDive,
                durationSec,
                sectionTitle,
                originalIndex: originalIndex++
            };
            targets.push(meta);

            const parent = detail.parentElement;
            if (parent) {
                const groupKey = sectionTitle || "__root__";
                const mapKey = parent;
                if (!videoGroupMap.has(mapKey)) videoGroupMap.set(mapKey, new Map());
                const parentSections = videoGroupMap.get(mapKey);
                if (!parentSections.has(groupKey)) {
                    const firstEl = anchorEl || detail;
                    const group = {
                        parent,
                        insertBeforeEl: firstEl.previousElementSibling,
                        items: []
                    };
                    parentSections.set(groupKey, group);
                    sortableVideoGroups.push(group);
                }
                parentSections.get(groupKey).items.push(meta);
            }
        });

        if (targets.length === 0) return;

        // Facet definitions: OR within group, AND across groups.
        const RESOURCE_FACETS = [
            { key: "FRESH", group: "freshness", tier: "primary", label: freshLabel, urlAlias: "FRESH-2025-2026" },
            { key: "HIDE-LEGACY", group: "legacy", tier: "primary", label: "Hide Legacy" },
            { key: "DE FACTO STANDARD", group: "maturity", tier: "primary", label: "De Facto Standard" },
            { key: "ENTERPRISE-STABLE", group: "maturity", tier: "primary", label: "Enterprise Stable" },
            { key: "EMERGING", group: "maturity", tier: "primary", label: "Emerging" },
            { key: "OFFICIAL-DOCS", group: "source", tier: "primary", label: "Official Docs" },
            { key: "GITHUB", group: "source", tier: "primary", label: "GitHub" },
            { key: "CNCF", group: "topic", tier: "secondary", label: "CNCF" },
            { key: "AI-MCP", group: "topic", tier: "secondary", label: "AI & MCP" },
            { key: "RAG-OKF", group: "topic", tier: "secondary", label: "RAG & OKF" },
            { key: "SOVEREIGN-EU", group: "topic", tier: "secondary", label: "Sovereign EU" },
            { key: "GUIDE", group: "source", tier: "secondary", label: "Guide" },
            { key: "CASE STUDY", group: "source", tier: "secondary", label: "Case Study" },
            { key: "SPANISH", group: "lang", tier: "secondary", label: "Spanish" }
        ];

        const VIDEO_FACETS = [
            { key: "NUBENETES", group: "channel", tier: "primary", label: "@nubenetes" },
            { key: "EXTERNAL", group: "channel", tier: "primary", label: "Community" },
            { key: "PLAYLIST", group: "format", tier: "primary", label: "Playlist" },
            { key: "PODCAST", group: "format", tier: "primary", label: "Podcast" },
            { key: "DEEP-DIVE", group: "format", tier: "primary", label: "Deep Dive" },
            { key: "SHORT", group: "format", tier: "primary", label: "Short" },
            { key: "SPANISH", group: "lang", tier: "primary", label: "Spanish" },
            { key: "ENGLISH", group: "lang", tier: "secondary", label: "English" },
            { key: "AI-MCP", group: "topic", tier: "secondary", label: "AI & MCP" },
            { key: "CNCF", group: "topic", tier: "secondary", label: "CNCF" },
            { key: "SOVEREIGN-EU", group: "topic", tier: "secondary", label: "Sovereign EU" }
        ];

        const ALL_FACETS = isVideoPage ? VIDEO_FACETS : RESOURCE_FACETS;
        const facetByKey = new Map();
        const urlKeyAliases = new Map();
        ALL_FACETS.forEach(f => {
            facetByKey.set(f.key, f);
            if (f.urlAlias) urlKeyAliases.set(f.urlAlias, f.key);
        });

        function matchesSingleFilter(item, filterKey) {
            if (isVideoPage) {
                if (filterKey === "NUBENETES") return Boolean(item.isNubenetes);
                if (filterKey === "EXTERNAL") return !item.isNubenetes;
                if (filterKey === "PLAYLIST") return Boolean(item.isPlaylist);
                if (filterKey === "PODCAST") return Boolean(item.isPodcast);
                if (filterKey === "DEEP-DIVE") return Boolean(item.isDeepDive);
                if (filterKey === "SHORT") return Boolean(item.isShort);
                if (filterKey === "SPANISH") return Boolean(item.isSpanish);
                if (filterKey === "ENGLISH") return !item.isSpanish;
            }
            if (filterKey === "SPANISH") {
                return item.tags.some(tag => tag.includes("SPANISH"));
            }
            if (filterKey === "AI-MCP") {
                return item.tags.some(tag =>
                    ["[AI]", "[MCP]", "[LLM]", "[GPU]", "[MLOPS]", "[CLOUD-AI]"].some(k => tag.includes(k))
                ) || /\b(mcp|llm|vllm|gpu|agentic|ai agent|copilot|foundry)\b/.test(item.text);
            }
            if (filterKey === "RAG-OKF") {
                return item.tags.some(tag =>
                    ["[RAG]", "[OKF]", "[GRAPHRAG]"].some(k => tag.includes(k))
                ) || /\b(rag|okf|open knowledge format|graphrag|pageindex|vectorless|mem0|graphiti|letta)\b/.test(item.text);
            }
            if (filterKey === "SOVEREIGN-EU") {
                return item.tags.some(tag => tag.includes("[SOVEREIGN-EU]")) || /\b(sovereign|ens alto|secnumcloud|bsi c5|dora|eu data act|gaia-x|arsys|gigas|alhambra|telefonica|stackscale|ovhcloud|scaleway|outscale|hetzner|ionos|stackit|exoscale|upcloud|aruba|seeweb|civo|cleura|elastx|nebius)\b/.test(item.text);
            }
            if (filterKey === "FRESH" || filterKey === "FRESH-2025-2026") {
                return item.year >= freshMinYear;
            }
            if (filterKey === "HIDE-LEGACY") {
                return !item.isLegacy;
            }
            if (filterKey === "GITHUB") {
                return item.isGitHub;
            }
            if (filterKey === "CNCF") {
                return item.tags.some(tag => tag.includes("CNCF")) || /\b(cncf|graduated|incubating)\b/.test(item.text);
            }
            if (filterKey === "OFFICIAL-DOCS") {
                const href = item.href || "";
                return [
                    "learn.microsoft.com", "kubernetes.io", "cloud.google.com", "docs.aws.amazon.com",
                    "developer.hashicorp.com", "docs.redhat.com", "cncf.io", "opentelemetry.io",
                    "istio.io", "cilium.io", "argo-cd.readthedocs.io", "fluxcd.io", "docs.docker.com"
                ].some(host => href.includes(host));
            }
            return item.tags.some(tag => tag.includes(filterKey));
        }

        // Compute baseline page counts and omit 0-match or redundant single-option pills.
        const totalMatchesByKey = new Map();
        ALL_FACETS.forEach(f => {
            let count = 0;
            targets.forEach(item => {
                if (matchesSingleFilter(item, f.key)) count++;
            });
            totalMatchesByKey.set(f.key, count);
        });

        const availableFacets = ALL_FACETS.filter(f => {
            const c = totalMatchesByKey.get(f.key) || 0;
            if (c === 0) return false;
            if (isVideoPage && f.key === "ENGLISH" && (totalMatchesByKey.get("SPANISH") || 0) === 0) return false;
            if (f.key === "HIDE-LEGACY" && c === targets.length) return false;
            if (f.key === "EXTERNAL" && (totalMatchesByKey.get("NUBENETES") || 0) === 0) return false;
            if (f.key === "NUBENETES" && (totalMatchesByKey.get("EXTERNAL") || 0) === 0) return false;
            return true;
        });

        const primaryFacets = availableFacets.filter(f => f.tier === "primary");
        const secondaryFacets = availableFacets.filter(f => f.tier === "secondary");

        // Build contextual sort options.
        const sortOptions = [];
        if (isVideoPage) {
            sortOptions.push({ value: "default", label: "Curated" });
            if (targets.filter(t => t.year > 0).length >= 2) {
                sortOptions.push({ value: "newest", label: "Newest" });
            }
            if (targets.filter(t => t.durationSec > 0).length >= 2) {
                sortOptions.push({ value: "duration", label: "Longest" });
            }
            const nubCount = totalMatchesByKey.get("NUBENETES") || 0;
            if (nubCount > 0 && nubCount < targets.length) {
                sortOptions.push({ value: "nubenetes", label: "@nubenetes" });
            }
        } else {
            sortOptions.push({ value: "default", label: "Impact" });
            if (targets.some(t => t.year > 0)) {
                sortOptions.push({ value: "newest", label: "Newest" });
            }
            if (targets.some(t => t.ghStars >= 0)) {
                sortOptions.push({ value: "stars", label: "GitHub Stars" });
            }
        }
        const validSortKeys = new Set(sortOptions.map(o => o.value));
        const canFlatten = !isVideoPage && sortableLists.size >= 2;

        const sortButtonsHtml = sortOptions.map((opt, idx) =>
            `<button type="button" class="v2-seg-btn" data-sort="${escapeHtml(opt.value)}" aria-pressed="${idx === 0 ? "true" : "false"}">${escapeHtml(opt.label)}</button>`
        ).join("");

        const renderPillHtml = f => {
            const count = totalMatchesByKey.get(f.key) || 0;
            return `<button type="button" class="v2-pill" data-filter="${escapeHtml(f.key)}" data-group="${escapeHtml(f.group)}" data-tier="${escapeHtml(f.tier)}" aria-pressed="false"><span class="v2-pill-label">${escapeHtml(f.label)}</span><span class="v2-pill-count">${count}</span></button>`;
        };

        const primaryPillsHtml = primaryFacets.map(renderPillHtml).join("");
        const secondaryPillsHtml = secondaryFacets.map(renderPillHtml).join("");
        const moreToggleHtml = secondaryFacets.length > 0
            ? `<button type="button" class="v2-more-btn" aria-expanded="false" aria-controls="v2-more-pills">More filters <span class="v2-more-badge" hidden>0</span><span class="v2-more-chevron" aria-hidden="true">▾</span></button>`
            : "";
        const moreDrawerHtml = secondaryFacets.length > 0
            ? `<div id="v2-more-pills" class="v2-more-pills" role="group" aria-label="Additional filters" hidden>${secondaryPillsHtml}</div>`
            : "";

        const sortGroupHtml = sortOptions.length > 1
            ? `<div class="v2-sort-group">
                    <span id="v2-sort-label" class="v2-sort-label">Sort</span>
                    <div class="v2-segmented" role="toolbar" focusgroup="toolbar wrap" aria-labelledby="v2-sort-label">
                        <div class="v2-segmented-group" role="group" aria-label="Sort order">
                            ${sortButtonsHtml}
                        </div>
                    </div>
                </div>`
            : "";

        const flatToggleHtml = canFlatten
            ? `<button type="button" class="v2-flat-toggle" aria-pressed="false" hidden>Flatten sections</button>`
            : "";

        const filterContainer = document.createElement("section");
        filterContainer.className = "v2-filter-container";
        filterContainer.setAttribute("aria-label", isVideoPage ? "Video filters" : "Resource filters");
        filterContainer.innerHTML = `
            <div class="v2-filter-top">
                <div class="v2-search-wrapper">
                    <label for="v2-search-input" class="visually-hidden">${isVideoPage ? "Search videos on this page" : "Search resources on this page"}</label>
                    <input id="v2-search-input" name="q" type="search" class="v2-search-input" placeholder="${isVideoPage ? "Search videos (e.g. azure mcp)..." : "Search resources (e.g. kubernetes rbac)..."}" autocomplete="off" />
                    <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>
                    <button type="button" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>
                </div>
                ${sortGroupHtml}
            </div>
            <div class="v2-tag-pills" role="group" aria-label="${isVideoPage ? "Filter by channel, format, or language" : "Filter by maturity, source, or freshness"}">
                <button type="button" class="v2-pill active" data-filter="all" data-group="all" data-tier="primary" aria-pressed="true"><span class="v2-pill-label">All</span><span class="v2-pill-count">${targets.length}</span></button>
                ${primaryPillsHtml}
                ${moreToggleHtml}
            </div>
            ${moreDrawerHtml}
            <div class="v2-filter-stats">
                <span class="v2-stats-summary" aria-live="polite" aria-atomic="true">
                    Showing <strong class="v2-visible-count">${targets.length}</strong> of <strong class="v2-total-count">${targets.length}</strong> ${isVideoPage ? "videos" : "resources"}
                </span>
                <span class="v2-no-results" hidden>No ${isVideoPage ? "videos" : "resources"} match your active filters.</span>
                <div class="v2-stats-actions">
                    ${flatToggleHtml}
                    <button type="button" class="v2-reset-btn" hidden>Reset filters</button>
                </div>
            </div>
        `;

        // Insert directly after the main H1.
        if (h1 && h1.nextSibling) {
            h1.parentNode.insertBefore(filterContainer, h1.nextSibling);
        } else {
            contentArea.insertBefore(filterContainer, contentArea.firstChild);
        }

        const searchInput = filterContainer.querySelector(".v2-search-input");
        const searchClear = filterContainer.querySelector(".v2-search-clear");
        const sortToolbar = filterContainer.querySelector(".v2-segmented");
        const sortButtons = Array.from(filterContainer.querySelectorAll(".v2-seg-btn"));
        const pills = Array.from(filterContainer.querySelectorAll(".v2-pill"));
        const allPill = pills.find(p => p.getAttribute("data-filter") === "all");
        const moreBtn = filterContainer.querySelector(".v2-more-btn");
        const moreBadge = filterContainer.querySelector(".v2-more-badge");
        const moreDrawer = filterContainer.querySelector(".v2-more-pills");
        const visibleCountSpan = filterContainer.querySelector(".v2-visible-count");
        const noResultsSpan = filterContainer.querySelector(".v2-no-results");
        const flatToggle = filterContainer.querySelector(".v2-flat-toggle");
        const resetBtn = filterContainer.querySelector(".v2-reset-btn");

        setupToolbarRovingTabindex(sortToolbar);

        const activeFilters = new Set();
        let searchText = "";
        let activeSort = "default";
        let flatView = false;
        let flatWrapEl = null;
        let liveDebounceTimer = null;

        function buildActiveGroupMap() {
            const groups = new Map();
            activeFilters.forEach(key => {
                const facet = facetByKey.get(key);
                if (!facet) return;
                if (!groups.has(facet.group)) groups.set(facet.group, []);
                groups.get(facet.group).push(key);
            });
            return groups;
        }

        function matchesGroupedFilters(item, groupMap, ignoreGroup) {
            for (const [group, keys] of groupMap.entries()) {
                if (ignoreGroup && group === ignoreGroup) continue;
                const matchesGroup = keys.some(k => matchesSingleFilter(item, k));
                if (!matchesGroup) return false;
            }
            return true;
        }

        function getResourceComparator(sortMode) {
            return (a, b) => {
                if (sortMode === "newest") {
                    return (b.year - a.year) || (b.ghStars - a.ghStars) || (b.impactStars - a.impactStars) || (a.originalIndex - b.originalIndex);
                }
                if (sortMode === "stars") {
                    return (b.ghStars - a.ghStars) || (b.year - a.year) || (b.impactStars - a.impactStars) || (a.originalIndex - b.originalIndex);
                }
                return a.originalIndex - b.originalIndex;
            };
        }

        function compareVideos(a, b) {
            if (activeSort === "newest") {
                return (b.year - a.year) || (a.originalIndex - b.originalIndex);
            }
            if (activeSort === "duration") {
                return (b.durationSec - a.durationSec) || (Number(b.isPlaylist) - Number(a.isPlaylist)) || (a.originalIndex - b.originalIndex);
            }
            if (activeSort === "nubenetes") {
                return (Number(b.isNubenetes) - Number(a.isNubenetes)) || (Number(b.isPlaylist) - Number(a.isPlaylist)) || (a.originalIndex - b.originalIndex);
            }
            return a.originalIndex - b.originalIndex;
        }

        function syncSortButtons() {
            sortButtons.forEach(btn => {
                const isActive = btn.getAttribute("data-sort") === activeSort;
                btn.setAttribute("aria-pressed", String(isActive));
            });
            if (flatToggle) {
                const showFlat = canFlatten && activeSort !== "default";
                flatToggle.hidden = !showFlat;
                if (!showFlat) flatView = false;
                flatToggle.setAttribute("aria-pressed", String(flatView));
                flatToggle.textContent = flatView ? "Grouped sections" : "Flatten sections";
            }
        }

        function syncMoreDrawer(forceOpen) {
            if (!moreBtn || !moreDrawer) return;
            let activeSecondaryCount = 0;
            activeFilters.forEach(key => {
                const f = facetByKey.get(key);
                if (f && f.tier === "secondary") activeSecondaryCount++;
            });
            if (moreBadge) {
                moreBadge.textContent = String(activeSecondaryCount);
                moreBadge.hidden = activeSecondaryCount === 0;
            }
            if (forceOpen === true) {
                moreDrawer.hidden = false;
                moreBtn.setAttribute("aria-expanded", "true");
            } else if (forceOpen === false) {
                moreDrawer.hidden = true;
                moreBtn.setAttribute("aria-expanded", "false");
            }
        }

        function syncPillStates() {
            const isAll = activeFilters.size === 0;
            pills.forEach(pill => {
                const key = pill.getAttribute("data-filter");
                const isActive = key === "all" ? isAll : activeFilters.has(key);
                pill.classList.toggle("active", isActive);
                pill.setAttribute("aria-pressed", String(isActive));
            });
            syncMoreDrawer();
        }

        function updatePillCounts(groupMap) {
            let searchMatchCount = 0;
            targets.forEach(item => {
                if (matchesSearchTokens(item.text, searchText)) searchMatchCount++;
            });
            if (allPill) {
                const cntEl = allPill.querySelector(".v2-pill-count");
                if (cntEl) cntEl.textContent = String(searchMatchCount);
            }

            pills.forEach(pill => {
                const key = pill.getAttribute("data-filter");
                if (key === "all") return;
                const group = pill.getAttribute("data-group");
                let count = 0;
                targets.forEach(item => {
                    if (!matchesSearchTokens(item.text, searchText)) return;
                    if (!matchesGroupedFilters(item, groupMap, group)) return;
                    if (matchesSingleFilter(item, key)) count++;
                });
                const cntEl = pill.querySelector(".v2-pill-count");
                if (cntEl) cntEl.textContent = String(count);
                pill.classList.toggle("v2-pill--zero", count === 0 && !activeFilters.has(key));
            });
        }

        function syncUrlState() {
            try {
                const url = new URL(window.location.href);
                if (searchText) {
                    url.searchParams.set("q", searchText);
                } else {
                    url.searchParams.delete("q");
                }
                if (activeFilters.size > 0) {
                    url.searchParams.set("f", Array.from(activeFilters).join(","));
                } else {
                    url.searchParams.delete("f");
                }
                if (activeSort !== "default") {
                    url.searchParams.set("sort", activeSort);
                } else {
                    url.searchParams.delete("sort");
                }
                if (flatView && activeSort !== "default" && canFlatten) {
                    url.searchParams.set("flat", "1");
                } else {
                    url.searchParams.delete("flat");
                }
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore history restrictions in sandboxed/file contexts.
            }
        }

        function clearFlatView() {
            if (flatWrapEl && flatWrapEl.parentNode) {
                flatWrapEl.parentNode.removeChild(flatWrapEl);
            }
            flatWrapEl = null;
            contentArea.querySelectorAll(".v2-flat-origin-hidden").forEach(el => {
                el.classList.remove("v2-flat-origin-hidden");
            });
        }

        function renderFlatView(matchedItems) {
            clearFlatView();
            if (!flatView || !canFlatten || activeSort === "default") return;

            const sorted = matchedItems.slice().sort(getResourceComparator(activeSort));

            // Hide original siblings after filterContainer while preserving filterContainer itself.
            let sib = filterContainer.nextElementSibling;
            while (sib) {
                sib.classList.add("v2-flat-origin-hidden");
                sib = sib.nextElementSibling;
            }

            const wrap = document.createElement("div");
            wrap.className = "v2-flat-results-wrap";
            const ul = document.createElement("ul");
            ul.className = "v2-flat-results";

            sorted.forEach(item => {
                const clone = item.element.cloneNode(true);
                clone.classList.remove("v2-filtered-hidden");
                if (item.sectionTitle) {
                    const badge = document.createElement("span");
                    badge.className = "v2-flat-origin";
                    badge.textContent = item.sectionTitle;
                    clone.appendChild(document.createTextNode(" "));
                    clone.appendChild(badge);
                }
                ul.appendChild(clone);
            });

            wrap.appendChild(ul);
            if (filterContainer.nextSibling) {
                filterContainer.parentNode.insertBefore(wrap, filterContainer.nextSibling);
            } else {
                filterContainer.parentNode.appendChild(wrap);
            }
            flatWrapEl = wrap;
        }

        function applySort() {
            if (!isVideoPage) {
                const cmp = getResourceComparator(activeSort);
                sortableLists.forEach((items, ul) => {
                    if (items.length < 2) return;
                    const sorted = items.slice().sort(cmp);
                    const itemEls = new Set(items.map(m => m.element));
                    const existingNonTargets = Array.from(ul.children).filter(child => !itemEls.has(child));
                    if (typeof ul.replaceChildren === "function") {
                        ul.replaceChildren(...sorted.map(m => m.element), ...existingNonTargets);
                    } else {
                        sorted.forEach(m => ul.appendChild(m.element));
                        existingNonTargets.forEach(c => ul.appendChild(c));
                    }
                });
            } else {
                sortableVideoGroups.forEach(group => {
                    if (group.items.length < 2) return;
                    const sorted = group.items.slice().sort(compareVideos);
                    const parent = group.parent;
                    let ref = group.insertBeforeEl ? group.insertBeforeEl.nextSibling : parent.firstChild;
                    // Avoid inserting before an element that belongs to the group itself while iterating.
                    const groupNodes = new Set();
                    group.items.forEach(m => {
                        if (m.anchorEl) groupNodes.add(m.anchorEl);
                        groupNodes.add(m.element);
                    });
                    while (ref && groupNodes.has(ref)) {
                        ref = ref.nextSibling;
                    }
                    sorted.forEach(m => {
                        if (m.anchorEl) {
                            parent.insertBefore(m.anchorEl, ref);
                        }
                        parent.insertBefore(m.element, ref);
                    });
                });
            }
        }

        function updateFilters(pushUrl = true) {
            const groupMap = buildActiveGroupMap();
            const matchedItems = [];

            targets.forEach(item => {
                const matchesSearch = matchesSearchTokens(item.text, searchText);
                const matchesAllGroups = matchesGroupedFilters(item, groupMap, null);

                if (matchesSearch && matchesAllGroups) {
                    item.element.classList.remove("v2-filtered-hidden");
                    if (item.anchorEl) item.anchorEl.classList.remove("v2-filtered-hidden");
                    matchedItems.push(item);
                } else {
                    item.element.classList.add("v2-filtered-hidden");
                    if (item.anchorEl) item.anchorEl.classList.add("v2-filtered-hidden");
                }
            });

            const visibleCount = matchedItems.length;
            updatePillCounts(groupMap);

            // Auto-expand archive blocks when search matches inside them, or hide empty archive blocks.
            const hasActiveQuery = Boolean(searchText) || activeFilters.size > 0;
            contentArea.querySelectorAll("details.archive").forEach(archiveEl => {
                const archiveItems = Array.from(archiveEl.querySelectorAll("ul > li"));
                if (archiveItems.length === 0) return;
                const visibleArchive = archiveItems.filter(li => !li.classList.contains("v2-filtered-hidden")).length;
                if (visibleArchive === 0) {
                    archiveEl.classList.add("v2-filtered-hidden");
                } else {
                    archiveEl.classList.remove("v2-filtered-hidden");
                    if (searchText) {
                        archiveEl.open = true;
                    } else if (!hasActiveQuery) {
                        archiveEl.open = false;
                    }
                }
            });

            // Restore any headings/siblings previously auto-hidden.
            contentArea.querySelectorAll("[data-v2-auto-hidden='1']").forEach(el => {
                el.classList.remove("v2-filtered-hidden");
                delete el.dataset.v2AutoHidden;
            });

            // Hide section headings bottom-up (H4 -> H3 -> H2) when their entire subtree has 0 visible items.
            const targetSet = new Set(targets.map(t => t.element));
            [4, 3, 2].forEach(level => {
                const stopTags = new Set();
                for (let lv = 1; lv <= level; lv++) stopTags.add(`H${lv}`);
                contentArea.querySelectorAll(`h${level}`).forEach(heading => {
                    let next = heading.nextElementSibling;
                    const siblings = [];
                    let totalItemsInSection = 0;
                    let visibleItemsInSection = 0;

                    while (next && !stopTags.has(next.tagName)) {
                        siblings.push(next);
                        if (targetSet.has(next)) {
                            totalItemsInSection++;
                            if (!next.classList.contains("v2-filtered-hidden")) visibleItemsInSection++;
                        } else if (next.querySelectorAll) {
                            next.querySelectorAll("li, details.note").forEach(el => {
                                if (targetSet.has(el)) {
                                    totalItemsInSection++;
                                    if (!el.classList.contains("v2-filtered-hidden")) visibleItemsInSection++;
                                }
                            });
                        }
                        next = next.nextElementSibling;
                    }

                    if (hasActiveQuery && totalItemsInSection > 0 && visibleItemsInSection === 0) {
                        heading.classList.add("v2-filtered-hidden");
                        heading.dataset.v2AutoHidden = "1";
                        siblings.forEach(sib => {
                            if (!targetSet.has(sib) && !/^H[1-6]$/.test(sib.tagName)) {
                                sib.classList.add("v2-filtered-hidden");
                                sib.dataset.v2AutoHidden = "1";
                            }
                        });
                    } else {
                        heading.classList.remove("v2-filtered-hidden");
                    }
                });
            });

            renderFlatView(matchedItems);

            if (resetBtn) {
                resetBtn.hidden = !(activeFilters.size > 0 || Boolean(searchText) || activeSort !== "default" || flatView);
            }

            // Debounce live-region count announcements to avoid screen-reader spam while typing.
            clearTimeout(liveDebounceTimer);
            liveDebounceTimer = setTimeout(() => {
                visibleCountSpan.textContent = String(visibleCount);
                noResultsSpan.hidden = visibleCount !== 0;
            }, 150);

            if (pushUrl) {
                syncUrlState();
            }
        }

        // Restore shareable filter state from URLSearchParams on initial load.
        const initialParams = new URLSearchParams(window.location.search);
        const initQ = (initialParams.get("q") || "").trim();
        const initF = (initialParams.get("f") || "").trim();
        const initSort = (initialParams.get("sort") || "").trim();
        const initFlat = initialParams.get("flat") === "1";

        if (initQ) {
            searchInput.value = initQ;
            searchText = initQ.toLowerCase();
            searchClear.hidden = false;
        }
        let openSecondaryOnInit = false;
        if (initF) {
            const availableKeys = new Set(availableFacets.map(f => f.key));
            initF.split(",").forEach(k => {
                const rawKey = k.trim();
                const mappedKey = urlKeyAliases.get(rawKey) || rawKey;
                if (mappedKey && mappedKey !== "all" && availableKeys.has(mappedKey)) {
                    activeFilters.add(mappedKey);
                    const f = facetByKey.get(mappedKey);
                    if (f && f.tier === "secondary") openSecondaryOnInit = true;
                }
            });
            syncPillStates();
            if (openSecondaryOnInit) syncMoreDrawer(true);
        }
        if (initSort && validSortKeys.has(initSort)) {
            activeSort = initSort;
            if (initFlat && canFlatten && activeSort !== "default") {
                flatView = true;
            }
            syncSortButtons();
            applySort();
        }
        if (initQ || activeFilters.size > 0 || flatView) {
            updateFilters(false);
        }

        searchInput.addEventListener("input", function (e) {
            searchText = e.target.value.toLowerCase().trim();
            searchClear.hidden = !searchText;
            updateFilters();
        });

        searchClear.addEventListener("click", function () {
            searchInput.value = "";
            searchText = "";
            searchClear.hidden = true;
            updateFilters();
            searchInput.focus();
        });

        sortButtons.forEach(btn => {
            btn.addEventListener("click", function () {
                const nextSort = this.getAttribute("data-sort") || "default";
                if (!validSortKeys.has(nextSort)) return;
                activeSort = nextSort;
                if (activeSort === "default") flatView = false;
                syncSortButtons();
                applySort();
                updateFilters();
            });
        });

        if (moreBtn && moreDrawer) {
            moreBtn.addEventListener("click", function () {
                const isOpen = !moreDrawer.hidden;
                syncMoreDrawer(!isOpen ? true : false);
            });
        }

        if (flatToggle) {
            flatToggle.addEventListener("click", function () {
                if (activeSort === "default" || !canFlatten) return;
                flatView = !flatView;
                syncSortButtons();
                updateFilters();
            });
        }

        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                activeFilters.clear();
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                activeSort = "default";
                flatView = false;
                clearFlatView();
                syncSortButtons();
                applySort();
                syncPillStates();
                syncMoreDrawer(false);
                updateFilters();
                searchInput.focus();
            });
        }

        pills.forEach(pill => {
            pill.addEventListener("click", function () {
                const key = this.getAttribute("data-filter");
                if (key === "all") {
                    activeFilters.clear();
                } else if (activeFilters.has(key)) {
                    activeFilters.delete(key);
                } else {
                    activeFilters.add(key);
                }
                syncPillStates();
                updateFilters();
            });
        });

        // Allow programmatic reset from tag-click handler.
        filterContainer.__resetAndFilter = function (tagText, rawText) {
            const normalizedTag = urlKeyAliases.get(tagText) || tagText;
            const matchingPill = pills.find(p => p.getAttribute("data-filter") === normalizedTag);
            activeFilters.clear();
            if (matchingPill && normalizedTag !== "all") {
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                activeFilters.add(normalizedTag);
                if (matchingPill.getAttribute("data-tier") === "secondary") {
                    syncMoreDrawer(true);
                }
                syncPillStates();
                updateFilters();
            } else {
                syncPillStates();
                searchInput.value = rawText;
                searchText = rawText.toLowerCase();
                searchClear.hidden = !searchText;
                updateFilters();
            }
            if (allPill) syncPillStates();
            filterContainer.scrollIntoView({ behavior: "smooth", block: "nearest" });
        };
    }

    // Make tag badges anywhere in the content act as filter triggers.
    function bindTagClicksOnce() {
        if (window.__v2TagClickBound) return;
        window.__v2TagClickBound = true;

        document.addEventListener("click", function (e) {
            const tagSpan = e.target.closest(".md-tag");
            if (!tagSpan) return;
            if (e.target.closest(".v2-filter-container")) return;

            const filterContainer = document.querySelector(".v2-filter-container");
            if (!filterContainer || typeof filterContainer.__resetAndFilter !== "function") return;

            let tagText = tagSpan.textContent.trim().replace(/[\[\]]/g, "").toUpperCase();
            if (tagText.includes("CONTENT")) tagText = tagText.replace(" CONTENT", "");
            filterContainer.__resetAndFilter(tagText, tagSpan.textContent.trim());
        });
    }

    // Lazy YouTube playback: click or Enter/Space on a poster to swap in a privacy-enhanced iframe.
    function initLazyVideos() {
        document.querySelectorAll(".video-lazy-container").forEach(container => {
            if (container.dataset.lazyBound) return;
            container.dataset.lazyBound = "1";
            const activate = () => {
                const rawUrl = container.getAttribute("data-video-url");
                const videoId = container.getAttribute("data-video-id");
                if (!rawUrl || !videoId) return;

                const videoUrl = rawUrl.replace("https://www.youtube.com/embed/", "https://www.youtube-nocookie.com/embed/");
                const iframe = document.createElement("iframe");
                iframe.setAttribute("width", "720");
                iframe.setAttribute("height", "405");
                const autoplayUrl = videoUrl.includes("?") ? `${videoUrl}&autoplay=1` : `${videoUrl}?autoplay=1`;
                iframe.setAttribute("src", autoplayUrl);
                iframe.setAttribute("title", "YouTube Video");
                iframe.setAttribute("frameborder", "0");
                iframe.setAttribute("allow", "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture");
                iframe.setAttribute("allowfullscreen", "true");
                iframe.style.border = "none";
                iframe.style.width = "100%";
                iframe.style.height = "100%";
                iframe.style.borderRadius = "8px";

                container.replaceChildren(iframe);
                container.style.cursor = "default";
            };
            container.addEventListener("click", activate);
            container.addEventListener("keydown", function (e) {
                if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    activate();
                }
            });
        });
    }

    // Conditionally load ai_atlas.js ONLY on pages mounting .ai-atlas-app.
    function ensureAiAtlasLoaded() {
        if (!document.querySelector(".ai-atlas-app")) return;
        if (window.__nbAiAtlasLoaded || window.__nbAiAtlasLoading) return;
        window.__nbAiAtlasLoading = true;
        const filterScript = document.querySelector('script[src*="v2_filter.js"]');
        const baseSrc = filterScript ? filterScript.getAttribute("src") : "/static/v2_filter.js";
        const atlasSrc = baseSrc.replace("v2_filter.js", "ai_atlas.js");
        const script = document.createElement("script");
        script.src = atlasSrc;
        script.async = true;
        document.head.appendChild(script);
    }

    // Press "/" outside form inputs to jump to the page search box.
    function bindSlashShortcutOnce() {
        if (window.__v2SlashShortcutBound) return;
        window.__v2SlashShortcutBound = true;
        document.addEventListener("keydown", function (e) {
            if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
            const active = document.activeElement;
            if (active && (["INPUT", "TEXTAREA", "SELECT"].includes(active.tagName) || active.isContentEditable)) return;
            const searchModalToggle = document.getElementById("__search");
            if (searchModalToggle && searchModalToggle.checked) return;
            const targetInput = document.getElementById("nb-bp-search") || document.getElementById("v2-search-input");
            if (!targetInput) return;
            e.preventDefault();
            targetInput.focus();
            targetInput.select();
        });
    }

    // Filterable Visual Architecture Blueprints Gallery (/blueprints/).
    function initBlueprintGallery() {
        const gallery = document.querySelector(".nb-bp-gallery");
        if (!gallery || gallery.dataset.bound === "1") return;
        gallery.dataset.bound = "1";

        const searchInput = gallery.querySelector("#nb-bp-search");
        const trackSelect = gallery.querySelector("#nb-bp-track");
        const pills = Array.from(gallery.querySelectorAll(".nb-bp-pill"));
        const resetBtn = gallery.querySelector("#nb-bp-reset");
        const visibleEl = gallery.querySelector("#nb-bp-visible");
        const cards = Array.from(gallery.querySelectorAll(".nb-bp-card"));
        const trackSections = Array.from(gallery.querySelectorAll(".nb-bp-track-section"));

        let activeTag = "all";

        const applyGalleryFilters = (pushUrl = true) => {
            const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
            const track = trackSelect ? trackSelect.value : "all";
            let visibleCount = 0;

            cards.forEach(card => {
                const haystack = (card.dataset.search || "").toLowerCase();
                const cardTrack = card.dataset.track || "";
                const cardTags = (card.dataset.tags || "").split("|");

                const okQ = matchesSearchTokens(haystack, q);
                const okTrack = track === "all" || cardTrack === track;
                const okTag = activeTag === "all" || cardTags.includes(activeTag);
                const match = okQ && okTrack && okTag;

                card.classList.toggle("nb-bp-hidden", !match);
                if (match) visibleCount++;
            });

            trackSections.forEach(sec => {
                const anyVisible = sec.querySelector(".nb-bp-card:not(.nb-bp-hidden)") !== null;
                sec.classList.toggle("nb-bp-hidden", !anyVisible);
            });

            if (visibleEl) visibleEl.textContent = String(visibleCount);
            if (resetBtn) resetBtn.hidden = !(q || track !== "all" || activeTag !== "all");

            if (pushUrl) {
                try {
                    const url = new URL(window.location.href);
                    q ? url.searchParams.set("q", q) : url.searchParams.delete("q");
                    track !== "all" ? url.searchParams.set("track", track) : url.searchParams.delete("track");
                    activeTag !== "all" ? url.searchParams.set("tag", activeTag) : url.searchParams.delete("tag");
                    window.history.replaceState(null, "", url.pathname + url.search + url.hash);
                } catch (_) {}
            }
        };

        const syncPills = () => {
            pills.forEach(p => {
                const isAct = p.dataset.bpFilter === activeTag;
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
        };

        if (searchInput) searchInput.addEventListener("input", () => applyGalleryFilters(true));
        if (trackSelect) trackSelect.addEventListener("change", () => applyGalleryFilters(true));
        pills.forEach(p => {
            p.addEventListener("click", () => {
                const nextTag = p.dataset.bpFilter || "all";
                activeTag = (activeTag === nextTag && nextTag !== "all") ? "all" : nextTag;
                syncPills();
                applyGalleryFilters(true);
            });
        });
        if (resetBtn) {
            resetBtn.addEventListener("click", () => {
                if (searchInput) searchInput.value = "";
                if (trackSelect) trackSelect.value = "all";
                activeTag = "all";
                syncPills();
                applyGalleryFilters(true);
            });
        }

        const params = new URLSearchParams(window.location.search);
        if (params.get("q") && searchInput) searchInput.value = params.get("q");
        if (params.get("track") && trackSelect) trackSelect.value = params.get("track");
        if (params.get("tag")) activeTag = params.get("tag");
        syncPills();
        if (params.get("q") || params.get("track") || params.get("tag")) applyGalleryFilters(false);
    }

    // Deep-link support for #video-<id>: auto-expand the collapsed ??? note card
    // and scroll it smoothly into view so Video Spotlight links open ready to play.
    function openTargetVideoFromHash() {
        const hash = window.location.hash || "";
        if (!hash.startsWith("#video-")) return;
        const anchorId = decodeURIComponent(hash.slice(1));
        const anchor = document.getElementById(anchorId);
        if (!anchor) return;

        let details = anchor.nextElementSibling;
        while (details && details.tagName !== "DETAILS") {
            details = details.nextElementSibling;
        }
        if (details && details.tagName === "DETAILS") {
            details.open = true;
            requestAnimationFrame(() => {
                details.scrollIntoView({ behavior: "smooth", block: "center" });
            });
        }
    }

    function bindVideoHashOnce() {
        if (window.__v2VideoHashBound) return;
        window.__v2VideoHashBound = true;
        window.addEventListener("hashchange", openTargetVideoFromHash);
    }

    function init() {
        initFilterWidget();
        initBlueprintGallery();
        initLazyVideos();
        openTargetVideoFromHash();
        ensureAiAtlasLoaded();
    }

    bindTagClicksOnce();
    bindVideoHashOnce();
    bindSlashShortcutOnce();

    if (typeof window.document$ !== "undefined" && typeof window.document$.subscribe === "function") {
        window.document$.subscribe(init);
    } else {
        document.addEventListener("DOMContentLoaded", init);
    }
})();

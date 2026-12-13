// Nubenetes V2 — in-page multi-filter, client-side sort, URL state & lazy video widget.
//
// IMPORTANT: The V2 theme enables `navigation.instant` (SPA-style page swaps),
// so `DOMContentLoaded` fires only on the very first load. We drive
// initialization through Material's `document$` observable, falling back to
// `DOMContentLoaded` when unavailable.

(function () {
    "use strict";

    function extractYear(text) {
        const match = text.match(/\((\d{4})\)/);
        return match ? parseInt(match[1], 10) : 0;
    }

    function extractGitHubStars(li) {
        const tags = li.querySelectorAll(".md-tag");
        for (const tag of tags) {
            const m = tag.textContent.match(/⭐\s*(\d+)/);
            if (m) return parseInt(m[1], 10);
        }
        return -1;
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

        const filterContainer = document.createElement("section");
        filterContainer.className = "v2-filter-container";
        filterContainer.setAttribute("aria-label", "Resource filters");
        filterContainer.innerHTML = `
            <div class="v2-filter-top">
                <div class="v2-search-wrapper">
                    <label for="v2-search-input" class="visually-hidden">Search resources on this page</label>
                    <input id="v2-search-input" name="q" type="search" class="v2-search-input" placeholder="Search resources on this page..." autocomplete="off" />
                    <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>
                    <button type="button" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>
                </div>
                <div class="v2-sort-group">
                    <label for="v2-sort-select" class="v2-sort-label">Sort</label>
                    <select id="v2-sort-select" name="sort" class="v2-sort-select">
                        <option value="default" selected>Impact (Default)</option>
                        <option value="newest">Newest Year</option>
                        <option value="stars">GitHub Stars</option>
                    </select>
                </div>
            </div>
            <div class="v2-tag-pills" role="group" aria-label="Filter by maturity, stack, or freshness">
                <button type="button" class="v2-pill active" data-filter="all" aria-pressed="true">All</button>
                <button type="button" class="v2-pill" data-filter="FRESH-2025-2026" aria-pressed="false">Fresh (2025–2026)</button>
                <button type="button" class="v2-pill" data-filter="HIDE-LEGACY" aria-pressed="false">Hide Legacy</button>
                <button type="button" class="v2-pill" data-filter="DE FACTO STANDARD" aria-pressed="false">De Facto Standard</button>
                <button type="button" class="v2-pill" data-filter="ENTERPRISE-STABLE" aria-pressed="false">Enterprise Stable</button>
                <button type="button" class="v2-pill" data-filter="EMERGING" aria-pressed="false">Emerging</button>
                <button type="button" class="v2-pill" data-filter="CNCF" aria-pressed="false">CNCF</button>
                <button type="button" class="v2-pill" data-filter="AI-MCP" aria-pressed="false">AI &amp; MCP</button>
                <button type="button" class="v2-pill" data-filter="RAG-OKF" aria-pressed="false">RAG &amp; OKF</button>
                <button type="button" class="v2-pill" data-filter="SOVEREIGN-EU" aria-pressed="false">Sovereign EU</button>
                <button type="button" class="v2-pill" data-filter="OFFICIAL-DOCS" aria-pressed="false">Official Docs</button>
                <button type="button" class="v2-pill" data-filter="GITHUB" aria-pressed="false">GitHub</button>
                <button type="button" class="v2-pill" data-filter="GUIDE" aria-pressed="false">Guide</button>
                <button type="button" class="v2-pill" data-filter="CASE STUDY" aria-pressed="false">Case Study</button>
                <button type="button" class="v2-pill" data-filter="SPANISH" aria-pressed="false">Spanish</button>
            </div>
            <div class="v2-filter-stats">
                <span class="v2-stats-summary" aria-live="polite" aria-atomic="true">
                    Showing <strong class="v2-visible-count">0</strong> of <strong class="v2-total-count">0</strong> resources
                </span>
                <span class="v2-no-results" hidden>No resources match your active filters.</span>
                <button type="button" class="v2-reset-btn" hidden>Reset filters</button>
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
        const sortSelect = filterContainer.querySelector(".v2-sort-select");
        const pills = Array.from(filterContainer.querySelectorAll(".v2-pill"));
        const allPill = pills.find(p => p.getAttribute("data-filter") === "all");
        const visibleCountSpan = filterContainer.querySelector(".v2-visible-count");
        const totalCountSpan = filterContainer.querySelector(".v2-total-count");
        const noResultsSpan = filterContainer.querySelector(".v2-no-results");
        const resetBtn = filterContainer.querySelector(".v2-reset-btn");

        // Collect filter targets (resource <li> and details.note blocks) with metadata for sort/filter.
        const targets = [];
        const sortableLists = new Map();
        let originalIndex = 0;

        listItems.forEach(item => {
            const anchor = item.querySelector("a[href]");
            if (!anchor) return;
            const textLower = item.textContent.toLowerCase();
            const tagsUpper = Array.from(item.querySelectorAll(".md-tag")).map(t => t.textContent.toUpperCase());
            const hrefLower = (anchor.getAttribute("href") || "").toLowerCase();
            const year = extractYear(textLower);
            const ghStars = extractGitHubStars(item);
            const idx = originalIndex++;
            const isCncfActive = tagsUpper.some(t => t.includes("CNCF GRADUATED") || t.includes("CNCF INCUBATING"));
            const isLegacy = tagsUpper.some(t => t.includes("LEGACY")) || Boolean(item.closest("details.archive")) || (year > 0 && year <= 2021 && !isCncfActive);

            const meta = {
                element: item,
                type: "li",
                text: textLower,
                href: hrefLower,
                tags: tagsUpper,
                isGitHub: hrefLower.includes("github.com/"),
                year,
                ghStars,
                isLegacy,
                originalIndex: idx
            };
            targets.push(meta);

            const parentUl = item.parentElement;
            if (parentUl && parentUl.tagName === "UL") {
                if (!sortableLists.has(parentUl)) sortableLists.set(parentUl, []);
                sortableLists.get(parentUl).push(meta);
            }
        });

        detailsItems.forEach(detail => {
            const summary = detail.querySelector("summary");
            const textLower = detail.textContent.toLowerCase();
            const year = extractYear(textLower);
            targets.push({
                element: detail,
                type: "details",
                text: textLower,
                tags: summary ? [summary.textContent.toUpperCase()] : [],
                isGitHub: textLower.includes("github.com"),
                year,
                ghStars: -1,
                isLegacy: year > 0 && year <= 2021,
                originalIndex: originalIndex++
            });
        });

        totalCountSpan.textContent = targets.length;
        visibleCountSpan.textContent = targets.length;

        const activeFilters = new Set();
        let searchText = "";
        let activeSort = "default";
        let liveDebounceTimer = null;

        function matchesSingleFilter(item, filterKey) {
            if (filterKey === "SPANISH") {
                return item.tags.some(tag => tag.includes("SPANISH"));
            }
            if (filterKey === "AI-MCP") {
                return item.tags.some(tag =>
                    ["[AI]", "[MCP]", "[LLM]", "[GPU]", "[MLOPS]", "[CLOUD-AI]"].some(k => tag.includes(k))
                ) || /\b(mcp|llm|vllm|gpu|agentic)\b/.test(item.text);
            }
            if (filterKey === "RAG-OKF") {
                return item.tags.some(tag =>
                    ["[RAG]", "[OKF]", "[GRAPHRAG]"].some(k => tag.includes(k))
                ) || /\b(rag|okf|open knowledge format|graphrag|pageindex|vectorless|mem0|graphiti|letta)\b/.test(item.text);
            }
            if (filterKey === "SOVEREIGN-EU") {
                return item.tags.some(tag => tag.includes("[SOVEREIGN-EU]")) || /\b(sovereign|ens alto|secnumcloud|bsi c5|dora|eu data act|gaia-x|arsys|gigas|alhambra|telefonica|stackscale|ovhcloud|scaleway|outscale|hetzner|ionos|stackit|exoscale|upcloud|aruba|seeweb|civo|cleura|elastx|nebius)\b/.test(item.text);
            }
            if (filterKey === "FRESH-2025-2026") {
                return item.year >= 2025;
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

        function syncPillStates() {
            const isAll = activeFilters.size === 0;
            pills.forEach(pill => {
                const key = pill.getAttribute("data-filter");
                const isActive = key === "all" ? isAll : activeFilters.has(key);
                pill.classList.toggle("active", isActive);
                pill.setAttribute("aria-pressed", String(isActive));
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
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore history restrictions in sandboxed/file contexts.
            }
        }

        function applySort() {
            sortableLists.forEach((items, ul) => {
                if (items.length < 2) return;
                const sorted = items.toSorted((a, b) => {
                    if (activeSort === "newest") {
                        return (b.year - a.year) || (b.ghStars - a.ghStars) || (a.originalIndex - b.originalIndex);
                    }
                    if (activeSort === "stars") {
                        return (b.ghStars - a.ghStars) || (b.year - a.year) || (a.originalIndex - b.originalIndex);
                    }
                    return a.originalIndex - b.originalIndex;
                });
                const existingNonTargets = Array.from(ul.children).filter(child => !items.some(m => m.element === child));
                ul.replaceChildren(...sorted.map(m => m.element), ...existingNonTargets);
            });
        }

        function updateFilters(pushUrl = true) {
            let visibleCount = 0;

            targets.forEach(item => {
                const matchesSearch = !searchText || item.text.includes(searchText);
                let matchesAllPills = true;
                for (const key of activeFilters) {
                    if (!matchesSingleFilter(item, key)) {
                        matchesAllPills = false;
                        break;
                    }
                }

                if (matchesSearch && matchesAllPills) {
                    item.element.classList.remove("v2-filtered-hidden");
                    visibleCount++;
                } else {
                    item.element.classList.add("v2-filtered-hidden");
                }
            });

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
                        } else {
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

            if (resetBtn) {
                resetBtn.hidden = !(activeFilters.size > 0 || Boolean(searchText) || activeSort !== "default");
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
        if (initQ) {
            searchInput.value = initQ;
            searchText = initQ.toLowerCase();
            searchClear.hidden = false;
        }
        if (initF) {
            const validKeys = new Set(pills.map(p => p.getAttribute("data-filter")));
            initF.split(",").forEach(k => {
                const trimmed = k.trim();
                if (trimmed && trimmed !== "all" && validKeys.has(trimmed)) {
                    activeFilters.add(trimmed);
                }
            });
            syncPillStates();
        }
        if (initSort && ["default", "newest", "stars"].includes(initSort)) {
            activeSort = initSort;
            sortSelect.value = initSort;
            applySort();
        }
        if (initQ || activeFilters.size > 0) {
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

        sortSelect.addEventListener("change", function (e) {
            activeSort = e.target.value;
            applySort();
            if (resetBtn) {
                resetBtn.hidden = !(activeFilters.size > 0 || Boolean(searchText) || activeSort !== "default");
            }
            syncUrlState();
        });

        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                activeFilters.clear();
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                activeSort = "default";
                sortSelect.value = "default";
                applySort();
                syncPillStates();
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
            const matchingPill = pills.find(p => p.getAttribute("data-filter") === tagText);
            activeFilters.clear();
            if (matchingPill && tagText !== "all") {
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                activeFilters.add(tagText);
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

                const okQ = !q || haystack.includes(q);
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

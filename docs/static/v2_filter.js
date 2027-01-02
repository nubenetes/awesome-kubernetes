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

    // Universal Query DSL (shared by category pages and /explore/ via window.NubenetesQueryDSL)
    function parseNumericValue(raw) {
        const m = String(raw || "").trim().toLowerCase().match(/^(\d+(?:\.\d+)?)\s*([km])?$/);
        if (!m) return NaN;
        let v = parseFloat(m[1]);
        if (m[2] === "k") v *= 1000;
        else if (m[2] === "m") v *= 1000000;
        return Math.round(v);
    }

    function parseNumericFilter(expr) {
        const s = String(expr || "").trim().toLowerCase();
        if (!s) return null;
        if (s === "na" || s === "none" || s === "undated") return { op: "none" };
        const range = s.match(/^(\d+(?:\.\d+)?[km]?)\.\.(\d+(?:\.\d+)?[km]?)$/);
        if (range) {
            return { op: "range", min: parseNumericValue(range[1]), max: parseNumericValue(range[2]) };
        }
        const cmp = s.match(/^(>=|<=|>|<|=)?\s*(\d+(?:\.\d+)?[km]?)$/);
        if (cmp) {
            return { op: cmp[1] || "=", val: parseNumericValue(cmp[2]) };
        }
        return null;
    }

    function matchNumeric(value, spec) {
        if (!spec) return true;
        if (spec.op === "none") return !Number.isFinite(value) || value <= 0;
        if (!Number.isFinite(value) || value <= 0) return false;
        if (spec.op === "range") return value >= spec.min && value <= spec.max;
        if (spec.op === ">=") return value >= spec.val;
        if (spec.op === "<=") return value <= spec.val;
        if (spec.op === ">") return value > spec.val;
        if (spec.op === "<") return value < spec.val;
        return value === spec.val;
    }

    function computeCutoffYM(monthsAgo) {
        const d = new Date();
        d.setMonth(d.getMonth() - monthsAgo);
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, "0");
        return `${y}-${m}`;
    }

    function computeCutoffYMD(daysAgo) {
        const d = new Date();
        d.setDate(d.getDate() - daysAgo);
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, "0");
        const day = String(d.getDate()).padStart(2, "0");
        return `${y}-${m}-${day}`;
    }

    function matchDateFilter(dateStr, rawExpr) {
        const expr = String(rawExpr || "").trim().toLowerCase();
        if (!expr) return true;
        if (expr === "none" || expr === "na") return !dateStr;
        if (!dateStr) return false;
        const norm = String(dateStr).slice(0, 10);
        const relM = expr.match(/^(\d+)m$/);
        if (relM) {
            const cut = computeCutoffYM(parseInt(relM[1], 10));
            return norm.slice(0, 7) >= cut;
        }
        const relD = expr.match(/^(\d+)d$/);
        if (relD) {
            const cut = computeCutoffYMD(parseInt(relD[1], 10));
            const cmpTarget = norm.length >= 10 ? norm : `${norm.slice(0, 7)}-01`;
            return cmpTarget >= cut;
        }
        const relY = expr.match(/^(\d+)y$/);
        if (relY) {
            const cut = computeCutoffYM(parseInt(relY[1], 10) * 12);
            return norm.slice(0, 7) >= cut;
        }
        const range = expr.match(/^(\d{4}(?:-\d{2})?(?:-\d{2})?)\.\.(\d{4}(?:-\d{2})?(?:-\d{2})?)$/);
        if (range) {
            const a = range[1];
            const b = range[2];
            const lo = norm.slice(0, a.length);
            const hi = norm.slice(0, b.length);
            return lo >= a && hi <= b;
        }
        const cmp = expr.match(/^(>=|<=|>|<|=)?(\d{4}(?:-\d{2})?(?:-\d{2})?)$/);
        if (cmp) {
            const op = cmp[1] || "=";
            const target = cmp[2];
            const lhs = norm.slice(0, target.length);
            if (op === ">=") return lhs >= target;
            if (op === "<=") return lhs <= target;
            if (op === ">") return lhs > target;
            if (op === "<") return lhs < target;
            return lhs === target;
        }
        return norm.startsWith(expr);
    }

    function parseYearFilter(expr, currentYear) {
        const s = String(expr || "").trim().toLowerCase();
        if (!s) return null;
        if (s === "na" || s === "none" || s === "undated") return { op: "none" };
        const curY = Number.isFinite(currentYear) && currentYear > 0 ? currentYear : new Date().getFullYear();
        if (s === "this" || s === "current" || s === "0y") return { op: "=", val: curY };
        const relY = s.match(/^(\d{1,2})y$/);
        if (relY) {
            const n = parseInt(relY[1], 10);
            return { op: "range", min: curY - n, max: curY };
        }
        const closed = s.match(/^(\d{4})\s*(?:\.\.|-|–)\s*(\d{4})$/);
        if (closed) {
            const a = parseInt(closed[1], 10);
            const b = parseInt(closed[2], 10);
            return { op: "range", min: Math.min(a, b), max: Math.max(a, b) };
        }
        const openLo = s.match(/^(\d{4})\.\.$/);
        if (openLo) return { op: ">=", val: parseInt(openLo[1], 10) };
        const openHi = s.match(/^\.\.(\d{4})$/);
        if (openHi) return { op: "<=", val: parseInt(openHi[1], 10) };
        return parseNumericFilter(s);
    }

    function parseQueryDSL(rawQuery) {
        const terms = [];
        const excludedTerms = [];
        const operators = [];
        const src = String(rawQuery || "").trim();
        if (!src) return { terms, excludedTerms, operators, hasAny: false };

        const re = /(-)?(?:([a-z][a-z0-9_-]*):(?:"([^"]+)"|(\S+))|"([^"]+)"|(\S+))/gi;
        const KNOWN_OPS = new Set([
            "year", "y", "last", "pub", "published", "pushed", "push", "added",
            "stars", "gh", "impact", "license", "lic", "cncf", "archived",
            "type", "is", "level", "lang", "tag", "cat", "dim"
        ]);
        let m;
        while ((m = re.exec(src)) !== null) {
            const neg = Boolean(m[1]);
            const opKey = m[2] ? m[2].toLowerCase() : "";
            const opVal = m[3] || m[4] || "";
            const phrase = m[5] || "";
            const word = m[6] || "";

            if (opKey && KNOWN_OPS.has(opKey) && opVal) {
                operators.push({ key: opKey, val: opVal.toLowerCase(), neg });
            } else {
                const rawTok = (phrase || word || (opKey ? `${opKey}:${opVal}` : "")).toLowerCase().trim();
                if (!rawTok) continue;
                if (neg) excludedTerms.push(rawTok);
                else terms.push(rawTok);
            }
        }
        return {
            terms,
            excludedTerms,
            operators,
            hasAny: terms.length > 0 || excludedTerms.length > 0 || operators.length > 0
        };
    }

    function matchesSingleOperator(item, op) {
        const k = op.key;
        const v = op.val;
        const pubY = Number(item.publishedYear !== undefined ? item.publishedYear : item.year) || 0;
        const pushYM = String(item.pushedYM || "");
        const pushY = pushYM.length >= 4 ? parseInt(pushYM.slice(0, 4), 10) || 0 : 0;
        const effY = Number(item.effectiveYear || Math.max(pubY, pushY)) || 0;
        const addedYM = String(item.addedYM || "");
        const ghStars = Number(item.ghStars !== undefined ? item.ghStars : -1);
        const impactStars = Number(item.impactStars || 0);
        const lic = String(item.license || "").toLowerCase();
        const licKind = String(item.licenseKind || "").toLowerCase();
        const cncf = String(item.cncfStatus || "").toLowerCase();
        const isArch = Boolean(item.isArchived);
        const tags = Array.isArray(item.tags) ? item.tags : [];
        const text = String(item.text || "");
        const currentYear = new Date().getFullYear();

        if (k === "year" || k === "y" || k === "last") {
            return matchNumeric(effY, parseYearFilter(v, currentYear));
        }
        if (k === "pub" || k === "published") {
            return matchNumeric(pubY, parseYearFilter(v, currentYear));
        }
        if (k === "pushed" || k === "push") {
            return matchDateFilter(pushYM, v);
        }
        if (k === "added") {
            return matchDateFilter(addedYM, v);
        }
        if (k === "stars" || k === "gh") {
            const spec = parseNumericFilter(v);
            if (!spec) return false;
            if (spec.op === "none") return ghStars < 0;
            return ghStars >= 0 && matchNumeric(ghStars, spec);
        }
        if (k === "impact") {
            return matchNumeric(impactStars, parseNumericFilter(v));
        }
        if (k === "license" || k === "lic") {
            if (v === "permissive" || v === "foss") return licKind === "permissive";
            if (v === "restrictive" || v === "bsl" || v === "non-foss") return licKind === "restrictive";
            if (v === "copyleft") return licKind === "copyleft";
            if (v === "none" || v === "na" || v === "unknown") return !lic;
            return lic.includes(v);
        }
        if (k === "cncf") {
            if (v === "any" || v === "true" || v === "yes") return Boolean(cncf);
            if (v === "none" || v === "false" || v === "no") return !cncf;
            return cncf === v;
        }
        if (k === "archived") {
            if (v === "true" || v === "1" || v === "yes") return isArch;
            return !isArch;
        }
        if (k === "type" || k === "is") {
            if (v === "github") return Boolean(item.isGitHub);
            if (v === "video") return Boolean(item.isVideo);
            if (v === "docs" || v === "official" || v === "official-docs") return Boolean(item.isOfficialDocs);
            if (v === "guide") return Boolean(item.isGuide) || tags.some(t => t.includes("GUIDE"));
            if (v === "case-study" || v === "casestudy") return Boolean(item.isCaseStudy) || tags.some(t => t.includes("CASE STUDY"));
            if (v === "fresh") return effY >= currentYear - 2;
            if (v === "active") return pushY >= currentYear - 1;
            if (v === "legacy") return Boolean(item.isLegacy);
            if (v === "archived") return isArch;
            return String(item.resourceType || "").toLowerCase().includes(v) || text.includes(v);
        }
        if (k === "level") {
            return String(item.level || "").toLowerCase().includes(v) || tags.some(t => t.toLowerCase().includes(v));
        }
        if (k === "lang") {
            if (v === "es" || v === "spanish") return Boolean(item.isSpanish) || tags.some(t => t.includes("SPANISH"));
            if (v === "en" || v === "english") return !item.isSpanish && !tags.some(t => t.includes("SPANISH"));
            return text.includes(v);
        }
        if (k === "tag") {
            return tags.some(t => t.toLowerCase().includes(v));
        }
        if (k === "cat") {
            return String(item.catSlug || item.sectionTitle || "").toLowerCase().includes(v);
        }
        if (k === "dim") {
            return String(item.dimension || item.sectionTitle || "").toLowerCase().includes(v);
        }
        return true;
    }

    function matchesParsedQuery(item, parsed) {
        if (!parsed || !parsed.hasAny) return true;
        const haystack = String(item.text || "");
        for (let i = 0; i < parsed.terms.length; i++) {
            if (!haystack.includes(parsed.terms[i])) return false;
        }
        for (let i = 0; i < parsed.excludedTerms.length; i++) {
            if (haystack.includes(parsed.excludedTerms[i])) return false;
        }
        for (let i = 0; i < parsed.operators.length; i++) {
            const op = parsed.operators[i];
            const ok = matchesSingleOperator(item, op);
            if (op.neg ? ok : !ok) return false;
        }
        return true;
    }

    function reorderDomNodes(container, orderedNodes) {
        if (!container) return;
        const useMoveBefore = typeof container.moveBefore === "function";
        for (let i = 0; i < orderedNodes.length; i++) {
            if (useMoveBefore) container.moveBefore(orderedNodes[i], null);
            else container.appendChild(orderedNodes[i]);
        }
    }

    function classifyLicenseClient(licRaw) {
        const clean = String(licRaw || "").trim();
        const up = clean.toUpperCase();
        if (!clean || up === "N/A" || up === "NONE" || up === "NOASSERTION" || up === "NULL" || up === "UNKNOWN" || up === "OTHER") {
            return { license: "", kind: "" };
        }
        const low = clean.toLowerCase();
        if (["bsl", "busl", "sspl", "elv2", "elastic-2.0", "agpl", "commons-clause", "cc-by-nc", "fsl-", "rsal"].some(t => low.includes(t))) {
            return { license: clean, kind: "restrictive" };
        }
        if (["apache-2.0", "apache 2", "mit", "bsd", "isc", "mpl-2.0", "cc-by", "cc0", "unlicense", "0bsd", "zlib"].some(t => low.includes(t))) {
            return { license: clean, kind: "permissive" };
        }
        if (["gpl", "lgpl", "epl", "eupl"].some(t => low.includes(t))) {
            return { license: clean, kind: "copyleft" };
        }
        return { license: clean, kind: "other" };
    }

    window.NubenetesQueryDSL = {
        parseQuery: parseQueryDSL,
        parseYearFilter,
        matchesParsedQuery,
        classifyLicense: classifyLicenseClient,
        reorderDomNodes
    };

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

        const isVisibleItem = (b) => {
            if (!b || b.hidden) return false;
            if (typeof b.closest === "function" && b.closest("[hidden]")) return false;
            return true;
        };

        const activeBtn = items.find(b => b.getAttribute("aria-pressed") === "true" && isVisibleItem(b)) || items.find(isVisibleItem) || items[0];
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
            const visibleItems = items.filter(isVisibleItem);
            const currentIdx = visibleItems.indexOf(document.activeElement);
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
                nextIdx = (currentIdx + steps[e.key] + visibleItems.length) % visibleItems.length;
            } else if (e.key === "Home") {
                nextIdx = 0;
            } else if (e.key === "End") {
                nextIdx = visibleItems.length - 1;
            } else {
                return;
            }

            e.preventDefault();
            const nextBtn = visibleItems[nextIdx];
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

    function keepSidebarLinkVisible(linkEl) {
        if (!linkEl || typeof linkEl.getBoundingClientRect !== "function" || typeof linkEl.closest !== "function") {
            return;
        }
        const pad = 28;
        const boxes = [];
        const innerCatBox = linkEl.closest(".nb-bp-toc__cats--scrollable") || linkEl.closest(".nb-bp-toc__cats--global");
        if (innerCatBox) boxes.push(innerCatBox);
        const outerScroll = linkEl.closest(".md-sidebar__scrollwrap");
        if (outerScroll) boxes.push(outerScroll);

        boxes.forEach(box => {
            if (!box || typeof box.getBoundingClientRect !== "function") return;
            if (box.scrollHeight <= box.clientHeight + 2) return;
            const lr = linkEl.getBoundingClientRect();
            const br = box.getBoundingClientRect();
            if (lr.top < br.top + pad) {
                box.scrollTop -= (br.top + pad - lr.top);
            } else if (lr.bottom > br.bottom - pad) {
                box.scrollTop += (lr.bottom - (br.bottom - pad));
            }
        });
    }

    function syncMobileTocCount() {
        const countEl = document.getElementById("nb-mob-toc-count");
        if (!countEl) return;
        const pageTotal = document.getElementById("nb-page-toc-total");
        const bpTotal = document.getElementById("nb-bp-toc-total");
        const src = pageTotal || bpTotal;
        if (src) countEl.textContent = String((src.textContent || "").trim());
    }

    // --- Wave 3 helpers: Global Search Rescue, Share View, Primary Nav Sidebar ---

    function openGlobalPortalSearch(rawQuery) {
        const q = String(rawQuery || "").trim();
        const toggle = document.getElementById("__search");
        if (toggle) {
            toggle.checked = true;
            try {
                if (typeof Event === "function" && typeof toggle.dispatchEvent === "function") {
                    toggle.dispatchEvent(new Event("change", { bubbles: true }));
                }
            } catch (_) {}
        }
        const searchInput = document.querySelector(".md-search__input");
        if (searchInput) {
            if (q) searchInput.value = q;
            if (typeof searchInput.focus === "function") searchInput.focus();
            if (q) {
                ["input", "keyup"].forEach(evName => {
                    try {
                        if (typeof Event === "function" && typeof searchInput.dispatchEvent === "function") {
                            searchInput.dispatchEvent(new Event(evName, { bubbles: true }));
                        }
                    } catch (_) {}
                });
            }
        }
    }

    function isNodeConnected(el) {
        if (!el) return false;
        if (typeof el.isConnected === "boolean") return el.isConnected;
        let cur = el;
        while (cur && cur.parentNode) cur = cur.parentNode;
        return Boolean(document && (cur === document.body || cur === document));
    }

    function pruneDetachedShareSyncers() {
        for (let i = __nbShareSyncers.length - 1; i >= 0; i--) {
            if (!isNodeConnected(__nbShareSyncers[i].wrap)) {
                __nbShareSyncers.splice(i, 1);
            }
        }
    }

    function findActiveLocalSearchInput() {
        return document.getElementById("nb-exp-search")
            || document.getElementById("nb-bp-search")
            || document.getElementById("nb-vidhub-search")
            || document.getElementById("nb-tm-search")
            || document.getElementById("nb-digest-search")
            || document.getElementById("nb-tags-search")
            || document.getElementById("v2-search-input")
            || document.querySelector(".v2-search-input");
    }

    function initHomepageHeroAndQuerySearch() {
        const heroTrigger = document.getElementById("nb-hero-search-trigger");
        if (heroTrigger && heroTrigger.dataset.bound !== "1") {
            heroTrigger.dataset.bound = "1";
            heroTrigger.addEventListener("click", () => openGlobalPortalSearch(""));
        }
        const heroChips = document.querySelectorAll("[data-hero-q]");
        heroChips.forEach(chip => {
            if (chip.dataset.bound === "1") return;
            chip.dataset.bound = "1";
            chip.addEventListener("click", () => {
                openGlobalPortalSearch(chip.getAttribute("data-hero-q") || "");
            });
        });

        // Fulfill schema.org SearchAction https://nubenetes.com/?q={term} on pages without local filter
        if (!findActiveLocalSearchInput() && window.location && window.location.search) {
            try {
                const params = new URLSearchParams(window.location.search);
                const q = (params.get("q") || "").trim();
                if (q && window.__nbLastAutoGlobalQ !== window.location.href) {
                    window.__nbLastAutoGlobalQ = window.location.href;
                    openGlobalPortalSearch(q);
                }
            } catch (_) {}
        }
    }

    function syncContextualV1Bridge() {
        const pageV1Link = document.querySelector(".v2-intel-v1");
        const targetHref = (pageV1Link && pageV1Link.getAttribute("href"))
            ? pageV1Link.getAttribute("href")
            : "https://nubenetes.com/v1/";

        const priSidebar = document.querySelector(".md-sidebar--primary");
        if (priSidebar) {
            priSidebar.querySelectorAll("a[href]").forEach(a => {
                const href = a.getAttribute("href") || "";
                if (a.getAttribute("data-nb-v1-switch") === "1" || href === "https://nubenetes.com/v1/" || href === "/v1/") {
                    a.setAttribute("data-nb-v1-switch", "1");
                    a.setAttribute("href", targetHref);
                }
            });
        }

        const quickMuted = document.querySelector(".nb-quicknav__menu-muted");
        if (quickMuted) {
            quickMuted.setAttribute("data-nb-v1-switch", "1");
            quickMuted.setAttribute("href", targetHref);
        }
    }

    function initResponsiveTables() {
        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;
        const wraps = Array.from(contentArea.querySelectorAll(".md-typeset__scrollwrap"));
        if (!wraps.length) return;

        const updateWrap = (wrap) => {
            const sw = Number(wrap.scrollWidth || 0);
            const cw = Number(wrap.clientWidth || 0);
            const sl = Number(wrap.scrollLeft || 0);
            const overflows = sw > cw + 2;
            if (overflows) {
                if (wrap.getAttribute("tabindex") === null) wrap.setAttribute("tabindex", "0");
                if (!wrap.getAttribute("role")) wrap.setAttribute("role", "region");
                if (!wrap.getAttribute("aria-label")) {
                    let label = "Scrollable data table";
                    let prev = wrap.previousElementSibling;
                    while (prev) {
                        if (/^H[2-4]$/.test(prev.tagName)) {
                            const txt = (prev.textContent || "").trim();
                            if (txt) label = txt;
                            break;
                        }
                        prev = prev.previousElementSibling;
                    }
                    wrap.setAttribute("aria-label", label);
                }
            } else if (wrap.getAttribute("tabindex") === "0") {
                wrap.removeAttribute("tabindex");
            }
            wrap.classList.toggle("nb-table-more-left", overflows && sl > 2);
            wrap.classList.toggle("nb-table-more-right", overflows && (sl + cw < sw - 2));
        };

        if (!window.__nbTableResizeObs && typeof ResizeObserver === "function") {
            window.__nbTableResizeObs = new ResizeObserver(entries => {
                entries.forEach(en => {
                    if (en && en.target) updateWrap(en.target);
                });
            });
        }

        wraps.forEach(wrap => {
            if (wrap.dataset.nbTableBound === "1") {
                updateWrap(wrap);
                return;
            }
            wrap.dataset.nbTableBound = "1";
            wrap.addEventListener("scroll", () => updateWrap(wrap), { passive: true });
            updateWrap(wrap);
            if (window.__nbTableResizeObs) {
                try { window.__nbTableResizeObs.observe(wrap); } catch (_) {}
            }
        });
    }

    function syncSearchRescue(containerEl, rawQuery, visibleCount, pageKind) {
        if (!containerEl) return;
        const q = String(rawQuery || "").trim();
        let rescue = containerEl.querySelector(".nb-search-rescue");
        if (visibleCount > 0 || !q) {
            if (rescue) {
                rescue.hidden = true;
                rescue.setAttribute("hidden", "");
            }
            return;
        }
        if (!rescue) {
            rescue = document.createElement("div");
            rescue.className = "nb-search-rescue";
            containerEl.appendChild(rescue);
        }
        rescue.hidden = false;
        rescue.removeAttribute("hidden");
        rescue.replaceChildren();

        const label = document.createElement("span");
        label.className = "nb-search-rescue__label";
        label.textContent = `No local matches for \u201c${q}\u201d \u2014 search across Nubenetes:`;
        rescue.appendChild(label);

        const actions = document.createElement("div");
        actions.className = "nb-search-rescue__actions";

        const globalBtn = document.createElement("button");
        globalBtn.type = "button";
        globalBtn.className = "nb-search-rescue__btn nb-search-rescue__btn--primary";
        globalBtn.setAttribute("data-nb-rescue-global", "1");
        globalBtn.textContent = "\uD83D\uDD0D Search all 194 Hubs";
        globalBtn.addEventListener("click", () => openGlobalPortalSearch(q));
        actions.appendChild(globalBtn);

        const encQ = encodeURIComponent(q);
        if (pageKind !== "topic-map") {
            const tmLink = document.createElement("a");
            tmLink.className = "nb-search-rescue__btn";
            tmLink.setAttribute("href", `/topic-map/?q=${encQ}`);
            tmLink.textContent = "\uD83D\uDDFA\uFE0F Topic Map";
            actions.appendChild(tmLink);
        }
        if (pageKind !== "blueprints") {
            const bpLink = document.createElement("a");
            bpLink.className = "nb-search-rescue__btn";
            bpLink.setAttribute("href", `/blueprints/?q=${encQ}`);
            bpLink.textContent = "\uD83D\uDCD0 Blueprints";
            actions.appendChild(bpLink);
        }
        if (pageKind !== "videos") {
            const vidLink = document.createElement("a");
            vidLink.className = "nb-search-rescue__btn";
            vidLink.setAttribute("href", `/videos/?q=${encQ}`);
            vidLink.textContent = "\uD83C\uDFAC Video Hub";
            actions.appendChild(vidLink);
        }
        const advBtn = document.createElement("button");
        advBtn.type = "button";
        advBtn.className = "nb-search-rescue__btn";
        advBtn.setAttribute("data-nb-rescue-advisor", "1");
        advBtn.textContent = "\u2728 Ask AI Advisor";
        advBtn.addEventListener("click", () => openAdvisorWithLazyLoad({ query: q, autoSubmit: true }));
        actions.appendChild(advBtn);
        rescue.appendChild(actions);
    }

    const __nbShareTimers = typeof WeakMap === "function" ? new WeakMap() : null;
    let __nbShareLastMsg = "";
    const __nbShareSyncers = [];

    function legacyCopyText(text) {
        if (typeof document.execCommand !== "function" || !document.body) return false;
        const previousFocus = document.activeElement;
        const field = document.createElement("textarea");
        field.value = text;
        field.setAttribute("readonly", "");
        field.style.position = "fixed";
        field.style.top = "0";
        field.style.opacity = "0";
        document.body.appendChild(field);
        if (typeof field.select === "function") field.select();
        try {
            return Boolean(document.execCommand("copy"));
        } catch (_) {
            return false;
        } finally {
            field.remove();
            if (previousFocus && typeof previousFocus.focus === "function") {
                try { previousFocus.focus({ preventScroll: true }); } catch (_) {}
            }
        }
    }

    function reportShareResult(btn, tip, iconEl, ok) {
        if (__nbShareTimers && __nbShareTimers.has(btn)) {
            clearTimeout(__nbShareTimers.get(btn));
        }
        btn.removeAttribute("data-copied");
        btn.removeAttribute("data-failed");
        let message = ok ? "Link copied" : "Copy failed";
        if (message === __nbShareLastMsg) message += "\u00A0";
        __nbShareLastMsg = message;

        tip.textContent = "";
        btn.setAttribute(ok ? "data-copied" : "data-failed", "");
        if (iconEl) iconEl.textContent = ok ? "\u2713" : "\u26A0";
        const writeTip = () => { tip.textContent = message; };
        if (typeof requestAnimationFrame === "function") requestAnimationFrame(writeTip);
        else writeTip();

        const tid = setTimeout(() => {
            btn.removeAttribute("data-copied");
            btn.removeAttribute("data-failed");
            if (iconEl) iconEl.textContent = "\uD83D\uDD17";
            tip.textContent = "";
        }, 2000);
        if (__nbShareTimers) __nbShareTimers.set(btn, tid);
    }

    function mountShareViewControl(resetBtn) {
        if (!resetBtn || !resetBtn.parentNode) return { sync: () => {} };
        const parent = resetBtn.parentNode;
        const existingWrap = parent.querySelector(".v2-share-wrap");
        if (existingWrap) {
            return {
                sync: (hasActive) => {
                    const hasHash = Boolean(window.location && window.location.hash && window.location.hash.length > 1);
                    const show = Boolean(hasActive) || hasHash;
                    existingWrap.hidden = !show;
                    if (show) existingWrap.removeAttribute("hidden");
                    else existingWrap.setAttribute("hidden", "");
                }
            };
        }

        const wrap = document.createElement("span");
        wrap.className = "v2-share-wrap";
        wrap.hidden = true;
        wrap.setAttribute("hidden", "");

        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "v2-share-btn";

        const iconEl = document.createElement("span");
        iconEl.className = "v2-share-btn__icon";
        iconEl.setAttribute("aria-hidden", "true");
        iconEl.textContent = "\uD83D\uDD17";

        const labelEl = document.createElement("span");
        labelEl.className = "v2-share-btn__label";
        labelEl.textContent = "Share view";

        btn.appendChild(iconEl);
        btn.appendChild(labelEl);

        const tip = document.createElement("span");
        tip.className = "v2-share-tip";
        tip.setAttribute("role", "status");

        wrap.appendChild(btn);
        wrap.appendChild(tip);
        parent.insertBefore(wrap, resetBtn);

        btn.addEventListener("click", () => {
            const url = (window.location && window.location.href) ? String(window.location.href) : "";
            if (!url) return;
            const nav = (typeof navigator !== "undefined" && navigator) ? navigator : (window.navigator || null);
            if (nav && nav.clipboard && typeof nav.clipboard.writeText === "function") {
                Promise.resolve(nav.clipboard.writeText(url)).then(
                    () => reportShareResult(btn, tip, iconEl, true),
                    () => reportShareResult(btn, tip, iconEl, legacyCopyText(url))
                );
            } else {
                reportShareResult(btn, tip, iconEl, legacyCopyText(url));
            }
        });

        let lastActive = false;
        const sync = (hasActive) => {
            if (typeof hasActive === "boolean") lastActive = hasActive;
            const hasHash = Boolean(window.location && window.location.hash && window.location.hash.length > 1);
            const show = lastActive || hasHash;
            wrap.hidden = !show;
            if (show) wrap.removeAttribute("hidden");
            else wrap.setAttribute("hidden", "");
        };
        __nbShareSyncers.push({ wrap, sync });

        if (!window.__nbShareHashBound) {
            window.__nbShareHashBound = true;
            window.addEventListener("hashchange", () => {
                pruneDetachedShareSyncers();
                __nbShareSyncers.forEach(entry => { try { entry.sync(); } catch (_) {} });
            });
            document.addEventListener("click", (e) => {
                const t = e && e.target && typeof e.target.closest === "function" ? e.target : null;
                if (t && (t.closest("[data-page-toc-link]") || t.closest("[data-bp-toc-track]"))) {
                    setTimeout(() => {
                        pruneDetachedShareSyncers();
                        __nbShareSyncers.forEach(entry => { try { entry.sync(); } catch (_) {} });
                    }, 0);
                }
            });
        }

        return { sync };
    }

    const NB_CAT_COUNTS_STORAGE_KEY = "nb_v2_cat_counts_v1";
    const NB_PRI_OPEN_STORAGE_KEY = "nb_v2_pri_open_groups_v1";

    function loadPriOpenGroupsMap() {
        if (window.__nbPriOpenGroups && typeof window.__nbPriOpenGroups === "object") {
            return window.__nbPriOpenGroups;
        }
        try {
            if (typeof sessionStorage !== "undefined" && sessionStorage && typeof sessionStorage.getItem === "function") {
                const raw = sessionStorage.getItem(NB_PRI_OPEN_STORAGE_KEY);
                if (raw) {
                    const parsed = JSON.parse(raw);
                    if (parsed && typeof parsed === "object") {
                        window.__nbPriOpenGroups = parsed;
                        return parsed;
                    }
                }
            }
        } catch (_) {}
        window.__nbPriOpenGroups = {};
        return window.__nbPriOpenGroups;
    }

    function savePriOpenGroupsMap(map) {
        window.__nbPriOpenGroups = map;
        try {
            if (typeof sessionStorage !== "undefined" && sessionStorage && typeof sessionStorage.setItem === "function") {
                sessionStorage.setItem(NB_PRI_OPEN_STORAGE_KEY, JSON.stringify(map));
            }
        } catch (_) {}
    }

    function normalizePathname(hrefOrPath) {
        if (!hrefOrPath) return "";
        const raw = String(hrefOrPath).trim();
        if (!raw || raw.startsWith("#") || /^mailto:/i.test(raw) || /^javascript:/i.test(raw)) return "";
        try {
            const origin = (window.location && window.location.origin) ? window.location.origin : "https://nubenetes.com";
            const basePath = (window.location && window.location.pathname) ? window.location.pathname : "/";
            const parsed = new URL(raw, origin + basePath);
            if (parsed.origin !== origin) return "";
            const trimmed = parsed.pathname.replace(/^\/+|\/+$/g, "");
            return trimmed ? `/${trimmed}/` : "/";
        } catch (_) {
            return "";
        }
    }

    function syncQuickNavActiveState() {
        const quickNav = document.querySelector(".nb-quicknav");
        if (!quickNav) return;

        quickNav.querySelectorAll(".nb-quicknav__btn").forEach(btn => btn.classList.remove("is-active"));
        quickNav.querySelectorAll(".nb-quicknav__subtrigger").forEach(btn => btn.classList.remove("is-active"));
        quickNav.querySelectorAll("a").forEach(a => {
            a.classList.remove("is-active");
            a.removeAttribute("aria-current");
        });

        const currPath = normalizePathname(window.location ? window.location.pathname : "");
        if (!currPath || currPath === "/") return;

        const DOMAIN_MENUS = new Set([
            "nb-pop-blueprints", "nb-pop-digest", "nb-pop-videos", "nb-pop-k8s",
            "nb-pop-delivery", "nb-pop-iac", "nb-pop-cloud", "nb-pop-net",
            "nb-pop-sec", "nb-pop-obs", "nb-pop-aidata", "nb-pop-dev"
        ]);

        let bestBtn = null;
        let bestScore = 0;

        quickNav.querySelectorAll(".nb-quicknav__group").forEach(grp => {
            const topBtn = grp.querySelector(".nb-quicknav__btn");
            const popTarget = topBtn ? (topBtn.getAttribute("popovertarget") || "") : "";
            let groupScore = 0;

            grp.querySelectorAll("a[href]").forEach(a => {
                if (a.classList.contains("nb-quicknav__menu-muted")) return;
                const rawHref = a.getAttribute("href") || "";
                if (rawHref.includes("#")) return;
                if (normalizePathname(rawHref) !== currPath) return;

                a.classList.add("is-active");
                a.setAttribute("aria-current", "page");

                let subWrap = null;
                let cur = a.parentElement;
                while (cur && cur !== grp) {
                    if (cur.classList && cur.classList.contains("nb-quicknav__subwrap")) {
                        subWrap = cur;
                        break;
                    }
                    cur = cur.parentElement;
                }
                if (subWrap) {
                    const subTrig = Array.from(subWrap.children).find(c => c.classList && c.classList.contains("nb-quicknav__subtrigger"));
                    if (subTrig) subTrig.classList.add("is-active");
                }

                let score = 1;
                if (currPath === "/blueprints/" && popTarget === "nb-pop-blueprints") score = 4;
                else if (subWrap) score = 3;
                else if (DOMAIN_MENUS.has(popTarget)) score = 2;
                if (score > groupScore) groupScore = score;
            });

            if (topBtn && groupScore > bestScore) {
                bestScore = groupScore;
                bestBtn = topBtn;
            }
        });

        if (bestBtn) bestBtn.classList.add("is-active");
    }

    function loadCategoryCountsMap() {
        if (window.__nbCatCountsMap && typeof window.__nbCatCountsMap === "object") {
            return Promise.resolve(window.__nbCatCountsMap);
        }
        try {
            if (typeof sessionStorage !== "undefined" && sessionStorage && typeof sessionStorage.getItem === "function") {
                const cached = sessionStorage.getItem(NB_CAT_COUNTS_STORAGE_KEY);
                if (cached) {
                    const parsed = JSON.parse(cached);
                    if (parsed && typeof parsed === "object" && Object.keys(parsed).length > 0) {
                        window.__nbCatCountsMap = parsed;
                        return Promise.resolve(parsed);
                    }
                }
            }
        } catch (_) {}

        const fetchFn = (typeof fetch === "function") ? fetch : (window && typeof window.fetch === "function" ? window.fetch.bind(window) : null);
        if (!fetchFn) return Promise.resolve(null);

        if (!window.__nbCatCountsPromise) {
            window.__nbCatCountsPromise = Promise.resolve(fetchFn("/api/index.json"))
                .then(res => (res && res.ok && typeof res.json === "function") ? res.json() : null)
                .then(data => {
                    if (!data || !Array.isArray(data.categories)) return null;
                    const map = {};
                    data.categories.forEach(cat => {
                        if (cat && cat.slug && typeof cat.resource_count === "number" && cat.resource_count > 0) {
                            map[String(cat.slug)] = cat.resource_count;
                        }
                    });
                    if (Object.keys(map).length === 0) return null;
                    window.__nbCatCountsMap = map;
                    try {
                        if (typeof sessionStorage !== "undefined" && sessionStorage && typeof sessionStorage.setItem === "function") {
                            sessionStorage.setItem(NB_CAT_COUNTS_STORAGE_KEY, JSON.stringify(map));
                        }
                    } catch (_) {}
                    return map;
                })
                .catch(() => null);
        }
        return window.__nbCatCountsPromise;
    }

    function resolveNavCategorySlug(href) {
        if (!href) return "";
        const raw = String(href).trim();
        if (!raw || raw.startsWith("#") || /^https?:\/\//i.test(raw) || /^mailto:/i.test(raw)) return "";
        try {
            const origin = (window.location && window.location.origin) ? window.location.origin : "https://nubenetes.com";
            const basePath = (window.location && window.location.pathname) ? window.location.pathname : "/";
            const parsed = new URL(raw, origin + basePath);
            if (parsed.origin !== origin) return "";
            const trimmed = parsed.pathname.replace(/^\/+|\/+$/g, "");
            if (!trimmed || trimmed.includes("/")) return "";
            return trimmed;
        } catch (_) {
            return "";
        }
    }

    function scrollActivePrimaryNavIntoView(priNav) {
        if (!priNav) return;
        const activeLink = priNav.querySelector("a.md-nav__link--active");
        if (!activeLink) return;
        let cur = activeLink.parentElement;
        while (cur && cur !== priNav) {
            if (cur.tagName === "LI" && cur.classList.contains("md-nav__item--nested")) {
                const toggle = Array.from(cur.children).find(c => c.tagName === "INPUT" && c.classList.contains("md-nav__toggle"));
                const childNav = Array.from(cur.children).find(c => c.tagName === "NAV" && !c.classList.contains("md-nav--secondary"));
                if (toggle && !toggle.checked) {
                    toggle.checked = true;
                    if (childNav) childNav.setAttribute("aria-expanded", "true");
                }
            }
            cur = cur.parentElement;
        }
        const runScroll = () => keepSidebarLinkVisible(activeLink);
        if (typeof requestAnimationFrame === "function") requestAnimationFrame(runScroll);
        else runScroll();
    }

    function initPrimaryNavSidebar() {
        const priSidebar = document.querySelector(".md-sidebar--primary");
        if (!priSidebar) return;
        const priNav = priSidebar.querySelector("nav.md-nav--primary") || priSidebar.querySelector(".md-nav--primary");
        if (!priNav) return;
        if (priNav.querySelector("#nb-pri-toc")) {
            if (typeof priNav.__nbRefreshActiveState === "function") priNav.__nbRefreshActiveState();
            else scrollActivePrimaryNavIntoView(priNav);
            return;
        }

        const rootList = Array.from(priNav.children).find(c => c.tagName === "UL");
        if (!rootList) return;
        const topItems = Array.from(rootList.children).filter(c => c.tagName === "LI");
        if (topItems.length < 3) return;

        const currPath = normalizePathname(window.location ? window.location.pathname : "");
        const savedOpenMap = loadPriOpenGroupsMap();
        const META_GROUPS = new Set(["Portal Guide", "Agentic Video Hub", "Intelligence Digest"]);

        const groups = [];
        const entries = [];
        let totalLeafCount = 0;

        topItems.forEach(li => {
            const isNested = li.classList.contains("md-nav__item--nested");
            const toggle = isNested
                ? Array.from(li.children).find(c => c.tagName === "INPUT" && c.classList.contains("md-nav__toggle")) || null
                : null;
            const childNav = isNested
                ? Array.from(li.children).find(c => c.tagName === "NAV" && !c.classList.contains("md-nav--secondary")) || null
                : null;

            let labelEl = Array.from(li.children).find(c => c.tagName === "LABEL" || c.tagName === "A") || null;
            let groupIndexLink = null;
            if (isNested) {
                const containerDiv = Array.from(li.children).find(c => c.tagName === "DIV" && c.classList.contains("md-nav__container"));
                if (containerDiv) {
                    groupIndexLink = Array.from(containerDiv.children).find(c => c.tagName === "A") || null;
                    if (!labelEl && groupIndexLink) labelEl = groupIndexLink;
                }
            }

            const labelText = (groupIndexLink ? (groupIndexLink.textContent || "") : (labelEl ? (labelEl.textContent || "") : "")).trim();
            const labelHref = groupIndexLink
                ? (groupIndexLink.getAttribute("href") || "")
                : ((!isNested && labelEl && labelEl.tagName === "A") ? (labelEl.getAttribute("href") || "") : "");
            const normHref = normalizePathname(labelHref);
            const isV1Switch = Boolean(
                (!isNested && labelEl && labelEl.tagName === "A")
                && (labelEl.getAttribute("data-nb-v1-switch") === "1" || labelHref === "https://nubenetes.com/v1/" || labelHref === "/v1/")
            );

            const childrenMeta = [];
            if (childNav) {
                const subUl = Array.from(childNav.children).find(c => c.tagName === "UL");
                if (subUl) {
                    Array.from(subUl.children).forEach(subLi => {
                        if (subLi.tagName !== "LI") return;
                        const subA = Array.from(subLi.children).find(c => c.tagName === "A") || subLi.querySelector("a");
                        const txt = subA ? (subA.textContent || "").trim() : (subLi.textContent || "").trim();
                        const href = subA ? (subA.getAttribute("href") || "") : "";
                        const slug = resolveNavCategorySlug(href);
                        const chNorm = normalizePathname(href);
                        childrenMeta.push({
                            li: subLi,
                            link: subA || null,
                            title: txt,
                            href,
                            slug,
                            normHref: chNorm,
                            text: `${txt} ${slug.replace(/-/g, " ")}`.toLowerCase(),
                            twinLi: null,
                            twinLink: null
                        });
                    });
                }
            }
            if (isNested) totalLeafCount += childrenMeta.length;
            else totalLeafCount += 1;

            const isQuickAccess = !isNested || META_GROUPS.has(labelText);
            const entry = {
                li,
                isNested,
                isQuickAccess,
                groupKey: labelText,
                toggle,
                childNav,
                link: (!isNested && labelEl && labelEl.tagName === "A") ? labelEl : null,
                groupIndexHref: groupIndexLink ? (groupIndexLink.getAttribute("href") || "") : "",
                labelText,
                labelHref,
                normHref,
                isV1Switch,
                text: `${labelText} ${resolveNavCategorySlug(labelHref).replace(/-/g, " ")}`.toLowerCase(),
                children: childrenMeta,
                grpDiv: null,
                toggleBtn: null,
                headerLinkOrBtn: null,
                countEl: null,
                subUl: null
            };
            entries.push(entry);
            if (isNested && toggle) groups.push(entry);
        });
        if (groups.length === 0) return;

        // Build twin #nb-pri-toc matching /blueprints/ (#nb-bp-toc) 1:1
        const priToc = document.createElement("div");
        priToc.id = "nb-pri-toc";
        priToc.className = "nb-bp-toc nb-pri-toc";

        const headerEl = document.createElement("div");
        headerEl.id = "nb-pri-nav-tools";
        headerEl.className = "nb-bp-toc__header";

        const headingSpan = document.createElement("span");
        headingSpan.className = "nb-bp-toc__heading";
        headingSpan.appendChild(document.createTextNode("Portal Hubs "));
        const totalBadge = document.createElement("span");
        totalBadge.id = "nb-pri-toc-total";
        totalBadge.className = "nb-bp-toc__total";
        totalBadge.textContent = String(totalLeafCount);
        headingSpan.appendChild(totalBadge);
        headerEl.appendChild(headingSpan);

        const toolsRow = document.createElement("div");
        toolsRow.className = "nb-bp-toc__tools";

        const resetBtn = document.createElement("button");
        resetBtn.type = "button";
        resetBtn.id = "nb-pri-nav-reset";
        resetBtn.className = "nb-bp-toc__tool-btn nb-bp-toc__tool-btn--reset";
        resetBtn.textContent = "Reset";
        resetBtn.hidden = true;
        resetBtn.setAttribute("hidden", "");
        toolsRow.appendChild(resetBtn);

        const collapseBtn = document.createElement("button");
        collapseBtn.type = "button";
        collapseBtn.id = "nb-pri-nav-collapse";
        collapseBtn.className = "nb-bp-toc__tool-btn";
        toolsRow.appendChild(collapseBtn);

        headerEl.appendChild(toolsRow);
        priToc.appendChild(headerEl);

        const filterWrap = document.createElement("div");
        filterWrap.className = "nb-bp-toc__filter";

        const filterInput = document.createElement("input");
        filterInput.type = "search";
        filterInput.id = "nb-pri-nav-filter";
        filterInput.className = "nb-bp-toc__filter-input";
        filterInput.setAttribute("placeholder", "Filter hubs\u2026");
        filterInput.setAttribute("aria-label", "Filter category hubs");
        filterInput.setAttribute("autocomplete", "off");

        const clearBtn = document.createElement("button");
        clearBtn.type = "button";
        clearBtn.id = "nb-pri-nav-clear";
        clearBtn.className = "nb-bp-toc__filter-clear";
        clearBtn.setAttribute("aria-label", "Clear category filter");
        clearBtn.textContent = "\u00d7";
        clearBtn.hidden = true;
        clearBtn.setAttribute("hidden", "");

        filterWrap.appendChild(filterInput);
        filterWrap.appendChild(clearBtn);
        priToc.appendChild(filterWrap);

        const tracksWrap = document.createElement("div");
        tracksWrap.className = "nb-bp-toc__tracks";
        tracksWrap.setAttribute("role", "region");
        tracksWrap.setAttribute("aria-label", "Portal Hubs");

        const showZones = entries.length >= 5;
        const quickEntries = showZones ? entries.filter(e => e.isQuickAccess) : entries;
        const dimEntries = showZones ? entries.filter(e => !e.isQuickAccess) : [];

        const makeZoneLabel = (title, countVal) => {
            const z = document.createElement("div");
            z.className = "nb-bp-toc__zone-label";
            const t = document.createElement("span");
            t.textContent = title;
            z.appendChild(t);
            if (typeof countVal === "number") {
                const c = document.createElement("span");
                c.className = "nb-bp-toc__count";
                c.textContent = String(countVal);
                z.appendChild(c);
            }
            return z;
        };

        const syncCollapseBtn = () => {
            const openCount = groups.filter(g => Boolean(g.toggle && g.toggle.checked)).length;
            const shouldCollapse = openCount >= Math.min(2, groups.length);
            collapseBtn.textContent = shouldCollapse ? "Collapse all" : "Expand all";
            collapseBtn.setAttribute("aria-expanded", String(shouldCollapse));
        };

        const setEntryOpen = (entry, open, persist) => {
            const isOpen = Boolean(open);
            if (entry.grpDiv) entry.grpDiv.classList.toggle("is-open", isOpen);
            if (entry.toggleBtn) entry.toggleBtn.setAttribute("aria-expanded", String(isOpen));
            if (entry.subUl) {
                entry.subUl.hidden = !isOpen;
                if (isOpen) entry.subUl.removeAttribute("hidden");
                else entry.subUl.setAttribute("hidden", "");
            }
            if (entry.toggle) entry.toggle.checked = isOpen;
            if (entry.childNav) entry.childNav.setAttribute("aria-expanded", String(isOpen));
            if (persist && entry.groupKey) {
                savedOpenMap[entry.groupKey] = isOpen;
                savePriOpenGroupsMap(savedOpenMap);
            }
        };

        const renderEntryInto = (entry, parentWrap) => {
            const grpDiv = document.createElement("div");
            grpDiv.className = "nb-bp-toc__group";
            entry.grpDiv = grpDiv;

            const rowDiv = document.createElement("div");
            rowDiv.className = "nb-bp-toc__track-row";

            if (!entry.isNested) {
                const spacer = document.createElement("span");
                spacer.className = "nb-bp-toc__spacer";
                spacer.setAttribute("aria-hidden", "true");
                rowDiv.appendChild(spacer);

                const a = document.createElement("a");
                a.className = "nb-bp-toc__track-link";
                a.setAttribute("href", entry.labelHref || "#");
                if (entry.isV1Switch) a.setAttribute("data-nb-v1-switch", "1");
                if (currPath && entry.normHref && entry.normHref === currPath && !entry.isV1Switch) {
                    a.classList.add("is-current");
                    a.setAttribute("aria-current", "page");
                }
                const lbl = document.createElement("span");
                lbl.className = "nb-bp-toc__label";
                lbl.textContent = entry.labelText;
                a.appendChild(lbl);
                rowDiv.appendChild(a);
                grpDiv.appendChild(rowDiv);
                entry.headerLinkOrBtn = a;
                parentWrap.appendChild(grpDiv);
                return;
            }

            grpDiv.setAttribute("data-pri-group", entry.groupKey);
            const hasActiveChild = Boolean(currPath && entry.children.some(ch => ch.normHref === currPath));
            const isIdxActive = Boolean(currPath && entry.normHref && entry.normHref === currPath);
            const hasSaved = Object.prototype.hasOwnProperty.call(savedOpenMap, entry.groupKey);
            const initOpen = hasActiveChild || isIdxActive || Boolean(entry.toggle && entry.toggle.checked) || (hasSaved ? Boolean(savedOpenMap[entry.groupKey]) : false);

            const toggleBtn = document.createElement("button");
            toggleBtn.type = "button";
            toggleBtn.className = "nb-bp-toc__toggle";
            toggleBtn.setAttribute("aria-expanded", String(initOpen));
            toggleBtn.setAttribute("aria-label", `Toggle ${entry.labelText}`);
            toggleBtn.textContent = "\u25b8";
            rowDiv.appendChild(toggleBtn);
            entry.toggleBtn = toggleBtn;

            const countSpan = document.createElement("span");
            countSpan.className = "nb-bp-toc__count";
            countSpan.setAttribute("data-pri-group-count", "1");
            countSpan.textContent = String(entry.children.length);
            entry.countEl = countSpan;

            let hdrEl;
            if (entry.groupIndexHref) {
                hdrEl = document.createElement("a");
                hdrEl.className = "nb-bp-toc__track-link";
                hdrEl.setAttribute("href", entry.groupIndexHref);
            } else {
                hdrEl = document.createElement("button");
                hdrEl.type = "button";
                hdrEl.className = "nb-bp-toc__track-link nb-pri-toc__group-btn";
                hdrEl.addEventListener("click", () => {
                    const nextOpen = !(entry.toggle && entry.toggle.checked);
                    setEntryOpen(entry, nextOpen, true);
                    syncCollapseBtn();
                });
            }
            if (isIdxActive || hasActiveChild) {
                hdrEl.classList.add("is-current");
                if (isIdxActive) hdrEl.setAttribute("aria-current", "page");
            }
            const lbl = document.createElement("span");
            lbl.className = "nb-bp-toc__label";
            lbl.textContent = entry.labelText;
            hdrEl.appendChild(lbl);
            hdrEl.appendChild(countSpan);
            rowDiv.appendChild(hdrEl);
            entry.headerLinkOrBtn = hdrEl;
            grpDiv.appendChild(rowDiv);

            const subUl = document.createElement("ul");
            subUl.className = entry.children.length > 22
                ? "nb-bp-toc__cats nb-bp-toc__cats--scrollable"
                : "nb-bp-toc__cats";
            entry.subUl = subUl;

            entry.children.forEach(ch => {
                const subLi = document.createElement("li");
                subLi.className = "nb-bp-toc__cat-item";
                const subA = document.createElement("a");
                subA.className = "nb-bp-toc__cat-link";
                subA.setAttribute("href", ch.href || "#");
                if (currPath && ch.normHref === currPath) {
                    subA.classList.add("is-active");
                    subA.setAttribute("aria-current", "page");
                }
                const clbl = document.createElement("span");
                clbl.className = "nb-bp-toc__cat-label";
                clbl.textContent = ch.title;
                subA.appendChild(clbl);
                subLi.appendChild(subA);
                subUl.appendChild(subLi);
                ch.twinLi = subLi;
                ch.twinLink = subA;
            });

            grpDiv.appendChild(subUl);
            parentWrap.appendChild(grpDiv);

            toggleBtn.addEventListener("click", () => {
                const nextOpen = !(entry.toggle && entry.toggle.checked);
                setEntryOpen(entry, nextOpen, true);
                syncCollapseBtn();
            });

            setEntryOpen(entry, initOpen, false);
        };

        if (showZones) {
            if (quickEntries.length > 0) {
                tracksWrap.appendChild(makeZoneLabel("Quick Access"));
                quickEntries.forEach(e => renderEntryInto(e, tracksWrap));
            }
            if (dimEntries.length > 0) {
                tracksWrap.appendChild(makeZoneLabel("Dimensions", dimEntries.length));
                dimEntries.forEach(e => renderEntryInto(e, tracksWrap));
            }
        } else {
            entries.forEach(e => renderEntryInto(e, tracksWrap));
        }

        priToc.appendChild(tracksWrap);

        const emptyNote = document.createElement("div");
        emptyNote.id = "nb-pri-nav-empty";
        emptyNote.className = "nb-pri-nav-empty";
        emptyNote.textContent = "No matching category hubs.";
        emptyNote.hidden = true;
        emptyNote.setAttribute("hidden", "");
        priToc.appendChild(emptyNote);

        priNav.insertBefore(priToc, rootList);
        priSidebar.classList.add("nb-pri-sidebar-active");

        const refreshActiveState = () => {
            const p = normalizePathname(window.location ? window.location.pathname : "");
            let activeEl = null;
            entries.forEach(entry => {
                if (!entry.isNested) {
                    const isCurr = Boolean(p && entry.normHref && entry.normHref === p && !entry.isV1Switch);
                    if (entry.headerLinkOrBtn) {
                        entry.headerLinkOrBtn.classList.toggle("is-current", isCurr);
                        if (isCurr) {
                            entry.headerLinkOrBtn.setAttribute("aria-current", "page");
                            activeEl = entry.headerLinkOrBtn;
                        } else {
                            entry.headerLinkOrBtn.removeAttribute("aria-current");
                        }
                    }
                    return;
                }
                let hasAct = false;
                entry.children.forEach(ch => {
                    const isAct = Boolean(p && ch.normHref === p);
                    if (ch.twinLink) {
                        ch.twinLink.classList.toggle("is-active", isAct);
                        if (isAct) {
                            ch.twinLink.setAttribute("aria-current", "page");
                            activeEl = ch.twinLink;
                        } else {
                            ch.twinLink.removeAttribute("aria-current");
                        }
                    }
                    if (isAct) hasAct = true;
                });
                const idxAct = Boolean(p && entry.normHref && entry.normHref === p);
                if (entry.headerLinkOrBtn) {
                    entry.headerLinkOrBtn.classList.toggle("is-current", idxAct || hasAct);
                    if (idxAct) {
                        entry.headerLinkOrBtn.setAttribute("aria-current", "page");
                        if (!activeEl) activeEl = entry.headerLinkOrBtn;
                    } else {
                        entry.headerLinkOrBtn.removeAttribute("aria-current");
                    }
                }
                if (hasAct || idxAct) {
                    setEntryOpen(entry, true, false);
                }
            });
            syncCollapseBtn();
            if (activeEl) {
                const runScroll = () => keepSidebarLinkVisible(activeEl);
                if (typeof requestAnimationFrame === "function") requestAnimationFrame(runScroll);
                else runScroll();
            }
        };
        priNav.__nbRefreshActiveState = refreshActiveState;

        let wasFiltering = false;
        let savedCheckedMap = new Map();

        const snapshotToggles = () => {
            savedCheckedMap = new Map();
            groups.forEach(g => {
                if (g.toggle) savedCheckedMap.set(g.toggle, Boolean(g.toggle.checked));
            });
        };

        const restoreToggles = () => {
            groups.forEach(g => {
                if (g.toggle && savedCheckedMap.has(g.toggle)) {
                    setEntryOpen(g, Boolean(savedCheckedMap.get(g.toggle)), false);
                }
            });
        };

        const applyNavFilter = () => {
            const q = (filterInput.value || "").trim().toLowerCase();
            clearBtn.hidden = !q;
            resetBtn.hidden = !q;
            if (q) {
                clearBtn.removeAttribute("hidden");
                resetBtn.removeAttribute("hidden");
            } else {
                clearBtn.setAttribute("hidden", "");
                resetBtn.setAttribute("hidden", "");
            }

            if (!q) {
                priNav.classList.remove("is-pri-filtering");
                entries.forEach(entry => {
                    entry.li.classList.remove("is-pri-nav-hidden");
                    if (entry.grpDiv) entry.grpDiv.classList.remove("is-toc-search-hidden");
                    if (entry.countEl) entry.countEl.textContent = String(entry.children.length);
                    entry.children.forEach(ch => {
                        ch.li.classList.remove("is-pri-nav-hidden");
                        if (ch.twinLi) ch.twinLi.classList.remove("is-toc-search-hidden");
                    });
                });
                totalBadge.textContent = String(totalLeafCount);
                if (wasFiltering) {
                    restoreToggles();
                    wasFiltering = false;
                }
                emptyNote.hidden = true;
                emptyNote.setAttribute("hidden", "");
                syncCollapseBtn();
                return;
            }

            if (!wasFiltering) {
                snapshotToggles();
                wasFiltering = true;
            }
            priNav.classList.add("is-pri-filtering");

            let visibleLeaves = 0;
            let visibleAny = false;
            entries.forEach(entry => {
                if (!entry.isNested) {
                    const hit = matchesSearchTokens(entry.text, q);
                    entry.li.classList.toggle("is-pri-nav-hidden", !hit);
                    if (entry.grpDiv) entry.grpDiv.classList.toggle("is-toc-search-hidden", !hit);
                    if (hit) {
                        visibleAny = true;
                        visibleLeaves++;
                    }
                    return;
                }
                const grpHit = matchesSearchTokens(entry.text, q);
                let matchedChildren = 0;
                entry.children.forEach(ch => {
                    const hit = grpHit || matchesSearchTokens(ch.text, q);
                    ch.li.classList.toggle("is-pri-nav-hidden", !hit);
                    if (ch.twinLi) ch.twinLi.classList.toggle("is-toc-search-hidden", !hit);
                    if (hit) matchedChildren++;
                });
                const showGrp = grpHit || matchedChildren > 0;
                entry.li.classList.toggle("is-pri-nav-hidden", !showGrp);
                if (entry.grpDiv) entry.grpDiv.classList.toggle("is-toc-search-hidden", !showGrp);
                if (entry.countEl) entry.countEl.textContent = String(matchedChildren);
                if (showGrp) {
                    visibleAny = true;
                    visibleLeaves += matchedChildren;
                    setEntryOpen(entry, matchedChildren > 0, false);
                }
            });

            totalBadge.textContent = String(visibleLeaves);
            emptyNote.hidden = visibleAny;
            if (visibleAny) emptyNote.setAttribute("hidden", "");
            else emptyNote.removeAttribute("hidden");
            syncCollapseBtn();
        };

        const clearFilter = () => {
            filterInput.value = "";
            applyNavFilter();
            if (typeof filterInput.focus === "function") filterInput.focus();
        };

        filterInput.addEventListener("input", applyNavFilter);
        filterInput.addEventListener("keydown", (ev) => {
            if (ev.key === "Escape" && filterInput.value) {
                ev.preventDefault();
                filterInput.value = "";
                applyNavFilter();
            } else if (ev.key === "Enter") {
                ev.preventDefault();
                let targetLink = null;
                for (let i = 0; i < entries.length; i++) {
                    const en = entries[i];
                    if (en.li.classList.contains("is-pri-nav-hidden")) continue;
                    if (!en.isNested && en.headerLinkOrBtn) {
                        targetLink = en.headerLinkOrBtn;
                        break;
                    }
                    const ch = en.children.find(c => !c.li.classList.contains("is-pri-nav-hidden") && c.twinLink);
                    if (ch) {
                        targetLink = ch.twinLink;
                        break;
                    }
                }
                if (targetLink && typeof targetLink.click === "function") targetLink.click();
            }
        });
        clearBtn.addEventListener("click", clearFilter);
        resetBtn.addEventListener("click", clearFilter);
        collapseBtn.addEventListener("click", () => {
            const openCount = groups.filter(g => Boolean(g.toggle && g.toggle.checked)).length;
            const targetOpen = openCount < Math.min(2, groups.length);
            groups.forEach(g => setEntryOpen(g, targetOpen, true));
            syncCollapseBtn();
        });
        groups.forEach(g => {
            if (g.toggle) {
                g.toggle.addEventListener("change", () => {
                    setEntryOpen(g, Boolean(g.toggle.checked), true);
                    syncCollapseBtn();
                });
            }
        });

        // Hydrate discrete category resource counts from /api/index.json (cached in sessionStorage)
        loadCategoryCountsMap().then(countsMap => {
            if (!countsMap) return;
            const hydrateIn = (container) => {
                container.querySelectorAll("a").forEach(a => {
                    if (a.querySelector(".nb-pri-nav-count")) return;
                    const slug = resolveNavCategorySlug(a.getAttribute("href") || "");
                    if (!slug || !Object.prototype.hasOwnProperty.call(countsMap, slug)) return;
                    const badge = document.createElement("span");
                    badge.className = "nb-bp-toc__count nb-pri-nav-count";
                    badge.textContent = String(countsMap[slug]);
                    a.appendChild(badge);
                });
            };
            hydrateIn(priToc);
            hydrateIn(rootList);
        });

        refreshActiveState();
        syncCollapseBtn();
    }

    function initFilterWidget() {
        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;

        // Guard against double-injection (document$ can emit more than once).
        if (contentArea.querySelector(".v2-filter-container")) return;

        // When a category page marks the curated links boundary with .v2-resources-start,
        // scope filtering, sorting, flattening, and empty-heading hiding strictly to the
        // curated links AFTER that marker so Architectural Blueprints and Essential Picks
        // above stay 100% readable and untouched.
        const resourcesStart = contentArea.querySelector(".v2-resources-start");
        let listItems = [];
        let detailsItems = [];
        if (resourcesStart) {
            let sib = resourcesStart.nextElementSibling;
            while (sib) {
                if (sib.matches && sib.matches("ul")) {
                    listItems.push(...Array.from(sib.querySelectorAll("li")));
                } else if (sib.querySelectorAll) {
                    listItems.push(...Array.from(sib.querySelectorAll("ul > li")));
                }
                if (sib.matches && sib.matches("details.note")) {
                    detailsItems.push(sib);
                } else if (sib.querySelectorAll) {
                    detailsItems.push(...Array.from(sib.querySelectorAll("details.note")));
                }
                sib = sib.nextElementSibling;
            }
        } else {
            listItems = Array.from(contentArea.querySelectorAll("ul > li"));
            detailsItems = Array.from(contentArea.querySelectorAll("details.note"));
        }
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
            h1.textContent.includes("Visual Architecture Blueprints") ||
            h1.textContent.includes("Global Resource Explorer") ||
            h1.textContent.includes("Connect Your AI to Nubenetes")
        )) {
            return;
        }

        const pathname = (window.location && window.location.pathname) ? window.location.pathname : "";
        const isVideoPage = detailsItems.length > 0 && (listItems.length === 0 || pathname.includes("/videos/"));

        const currentYear = new Date().getFullYear();
        const freshMinYear = currentYear - 2;
        const freshLabel = `Fresh (${freshMinYear}–${currentYear})`;
        const midMinYear = currentYear - 5;
        const midMaxYear = currentYear - 3;
        const classicMaxYear = currentYear - 6;
        const legacyMaxYear = currentYear - 5;

        const OFFICIAL_HOSTS = [
            "learn.microsoft.com", "kubernetes.io", "cloud.google.com", "docs.aws.amazon.com",
            "developer.hashicorp.com", "docs.redhat.com", "cncf.io", "opentelemetry.io",
            "istio.io", "cilium.io", "argo-cd.readthedocs.io", "fluxcd.io", "docs.docker.com",
            "docs.ansible.com", "prometheus.io", "grafana.com"
        ];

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
                const metaEl = item.querySelector(".v2-item-meta");
                const domYear = metaEl ? parseInt(metaEl.getAttribute("data-year") || "0", 10) || 0 : 0;
                const publishedYear = domYear > 0 ? domYear : extractYear(item, textLower);
                let pushedYM = metaEl ? (metaEl.getAttribute("data-pushed") || "").trim() : "";
                if (!pushedYM) {
                    const tagEls = Array.from(item.querySelectorAll(".md-tag"));
                    for (const tg of tagEls) {
                        const titleAttr = tg.getAttribute("title") || "";
                        const tm = titleAttr.match(/Last GitHub push:\s*(\d{4}-\d{2})/i);
                        if (tm) { pushedYM = tm[1]; break; }
                        const ttxt = (tg.textContent || "").trim();
                        const pm = ttxt.match(/(?:🟢|🕒)\s*(\d{4}(?:-\d{2})?)/);
                        if (pm) { pushedYM = pm[1]; break; }
                    }
                }
                const pushedYear = pushedYM.length >= 4 ? parseInt(pushedYM.slice(0, 4), 10) || 0 : 0;
                const effectiveYear = Math.max(publishedYear, pushedYear);
                const addedYM = metaEl ? (metaEl.getAttribute("data-added") || "").trim() : "";
                const domStarsRaw = metaEl ? metaEl.getAttribute("data-stars") : null;
                const ghStars = (domStarsRaw !== null && domStarsRaw !== "") ? parseInt(domStarsRaw, 10) : extractGitHubStars(item);
                const domImpactRaw = metaEl ? metaEl.getAttribute("data-impact") : null;
                const impactStars = (domImpactRaw !== null && domImpactRaw !== "") ? parseInt(domImpactRaw, 10) : extractImpactStars(textRaw);

                let license = metaEl ? (metaEl.getAttribute("data-lic") || "") : "";
                let licenseKind = metaEl ? (metaEl.getAttribute("data-lic-kind") || "") : "";
                if (!license) {
                    const tagEls = Array.from(item.querySelectorAll(".md-tag"));
                    for (const tg of tagEls) {
                        const lm = (tg.textContent || "").match(/⚖️\s*(.+)/);
                        if (lm) {
                            const info = classifyLicenseClient(lm[1].trim());
                            license = info.license;
                            licenseKind = info.kind;
                            break;
                        }
                    }
                }
                let cncfStatus = metaEl ? (metaEl.getAttribute("data-cncf") || "").toLowerCase() : "";
                if (!cncfStatus) {
                    if (tagsUpper.some(t => t.includes("CNCF GRADUATED"))) cncfStatus = "graduated";
                    else if (tagsUpper.some(t => t.includes("CNCF INCUBATING"))) cncfStatus = "incubating";
                    else if (tagsUpper.some(t => t.includes("CNCF SANDBOX"))) cncfStatus = "sandbox";
                }
                const isArchived = (metaEl && metaEl.getAttribute("data-archived") === "1")
                    || tagsUpper.some(t => t.includes("[ARCHIVED]") || t.includes("📦 ARCHIVED"));
                const level = metaEl ? (metaEl.getAttribute("data-level") || "") : (tagsUpper.some(t => t.includes("ARCHITECT LEVEL")) ? "architect" : "");
                const resourceType = metaEl ? (metaEl.getAttribute("data-type") || "") : "";
                const isOfficialDocs = OFFICIAL_HOSTS.some(host => hrefLower.includes(host));
                const idx = originalIndex++;
                const isCncfActive = cncfStatus === "graduated" || cncfStatus === "incubating";
                const isLegacy = isArchived || tagsUpper.some(t => t.includes("LEGACY")) || Boolean(item.closest("details.archive")) || (effectiveYear > 0 && effectiveYear <= legacyMaxYear && !isCncfActive);
                const isSpanish = tagsUpper.some(t => t.includes("SPANISH"));
                const sectionTitle = getSectionHeadingText(item);

                const meta = {
                    element: item,
                    type: "li",
                    text: textLower,
                    href: hrefLower,
                    tags: tagsUpper,
                    isGitHub: hrefLower.includes("github.com/"),
                    isVideo: Boolean(item.querySelector(".v2-inline-watch")) || hrefLower.includes("youtube.com/") || hrefLower.includes("youtu.be/"),
                    isOfficialDocs,
                    isArchived,
                    isSpanish,
                    year: effectiveYear,
                    publishedYear,
                    pushedYM,
                    pushedYear,
                    effectiveYear,
                    addedYM,
                    ghStars: Number.isFinite(ghStars) ? ghStars : -1,
                    impactStars: Number.isFinite(impactStars) ? impactStars : 0,
                    license,
                    licenseKind,
                    cncfStatus,
                    level,
                    resourceType,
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
            const dataChannel = lazyEl ? (lazyEl.getAttribute("data-channel") || "") : "";
            const dataFormat = lazyEl ? (lazyEl.getAttribute("data-format") || "") : "";
            const dataDur = lazyEl ? parseInt(lazyEl.getAttribute("data-duration-sec") || "-1", 10) : -1;
            const isPlaylist = dataFormat ? dataFormat === "playlist" : videoId.startsWith("playlist-");
            const isNubenetes = dataChannel ? dataChannel === "nubenetes" : (summaryText.includes("⭐ Nubenetes") || textLower.includes("@nubenetes") || (isPlaylist && !textLower.includes("official vendor")));
            const isVendor = dataChannel ? dataChannel === "vendor" : textLower.includes("official vendor");
            const isCommunity = dataChannel ? dataChannel === "community" : (!isNubenetes && !isVendor);
            const isSpanish = /\[SPANISH\b/i.test(textLower) || summaryText.includes("[ES]");
            const durationSec = (Number.isFinite(dataDur) && dataDur > 0) ? dataDur : extractDurationSeconds(summaryText);
            const isPodcast = dataFormat ? dataFormat === "podcast" : (/\bpodcast\b/i.test(summaryText) || /\bdeep dive podcast\b/i.test(textLower));
            const isShort = dataFormat ? dataFormat === "short" : (/\bshort\b|\[s\d{2}\//i.test(summaryText) || (durationSec > 0 && durationSec <= 180));
            const isDeepDive = dataFormat ? dataFormat === "deep-dive" : (!isPlaylist && !isPodcast && !isShort);
            const sectionTitle = getSectionHeadingText(anchorEl || detail);
            const dataThumb = lazyEl ? (lazyEl.getAttribute("data-thumb") || "") : "";
            const thumbUrl = dataThumb || ((!isPlaylist && videoId && !videoId.startsWith("playlist-") && videoId !== "embed-lazy") ? `https://i.ytimg.com/vi/${videoId}/mqdefault.jpg` : "");
            const dataEmbedUrl = lazyEl ? (lazyEl.getAttribute("data-video-url") || "") : "";
            const dataWatchUrl = lazyEl ? (lazyEl.getAttribute("data-watch-url") || "") : "";
            const dataHubUrl = lazyEl ? (lazyEl.getAttribute("data-hub-url") || "") : "";
            const dataHubLabel = lazyEl ? (lazyEl.getAttribute("data-hub-label") || "") : "";
            const dataTakeaway = lazyEl ? (lazyEl.getAttribute("data-takeaway") || "") : "";
            const dataYear = lazyEl ? parseInt(lazyEl.getAttribute("data-year") || "0", 10) : 0;
            const resolvedYear = (Number.isFinite(dataYear) && dataYear > 0) ? dataYear : year;
            const tagKeys = new Set();
            if (lazyEl) {
                (lazyEl.getAttribute("data-tags") || "").split("|").forEach(k => {
                    const clean = k.trim().toUpperCase();
                    if (clean) tagKeys.add(clean);
                });
            }
            const mdTagEls = Array.from(detail.querySelectorAll(".md-tag"));
            mdTagEls.forEach(t => {
                const dk = (t.getAttribute("data-vtag") || "").trim().toUpperCase();
                if (dk) tagKeys.add(dk);
            });
            const tagPairs = mdTagEls.map(t => ({
                key: (t.getAttribute("data-vtag") || "").trim().toUpperCase(),
                label: (t.textContent || "").trim()
            })).filter(x => x.label);
            const anchorId = anchorEl ? (anchorEl.id || "") : "";
            const cleanSummaryTitle = summaryText.replace(/^🎬\s*/, "").trim();

            // Progressively enhance <summary> with compact 16:9 poster thumb + 1-click Theatre button.
            if (isVideoPage && summary && summary.dataset && summary.dataset.v2Enhanced !== "1" && (thumbUrl || dataEmbedUrl)) {
                summary.dataset.v2Enhanced = "1";
                summary.classList.add("v2-vid-summary-enhanced");
                if (thumbUrl && typeof summary.insertBefore === "function") {
                    const thumbImg = document.createElement("img");
                    thumbImg.className = "v2-vid-row-thumb";
                    thumbImg.setAttribute("src", thumbUrl);
                    thumbImg.setAttribute("alt", "");
                    thumbImg.setAttribute("loading", "lazy");
                    thumbImg.setAttribute("decoding", "async");
                    thumbImg.setAttribute("aria-hidden", "true");
                    summary.insertBefore(thumbImg, summary.firstChild);
                }
                if (dataEmbedUrl && typeof summary.appendChild === "function") {
                    const swBtn = document.createElement("button");
                    swBtn.type = "button";
                    swBtn.className = "v2-inline-watch v2-summary-watch";
                    swBtn.setAttribute("data-yt-embed", dataEmbedUrl);
                    swBtn.setAttribute("data-yt-raw", dataWatchUrl || dataEmbedUrl);
                    swBtn.setAttribute("data-yt-title", cleanSummaryTitle || "YouTube Video");
                    swBtn.setAttribute("data-yt-short", isShort ? "1" : "0");
                    swBtn.setAttribute("aria-label", `Play ${cleanSummaryTitle || "video"} in theatre modal`);
                    swBtn.textContent = isPlaylist ? "▶ Playlist" : (isPodcast ? "🎙️ Play" : (isShort ? "▶ Short" : "▶ Play"));
                    swBtn.addEventListener("click", (ev) => {
                        ev.preventDefault();
                        if (typeof ev.stopPropagation === "function") ev.stopPropagation();
                        const dlg = ensureVideoTheatreModal();
                        if (dlg && typeof dlg.__openVideo === "function") {
                            dlg.__openVideo({
                                embedUrl: dataEmbedUrl,
                                rawUrl: dataWatchUrl || dataEmbedUrl,
                                title: cleanSummaryTitle || "YouTube Video",
                                isShort,
                                hubUrl: ""
                            });
                        }
                    });
                    summary.appendChild(swBtn);
                }
            }

            const meta = {
                element: detail,
                anchorEl,
                anchorId,
                type: "details",
                text: `${textLower} ${Array.from(tagKeys).join(" ").toLowerCase()}`,
                href: dataWatchUrl,
                tags: summaryText ? [summaryText.toUpperCase(), ...Array.from(tagKeys)] : Array.from(tagKeys),
                tagKeys,
                tagPairs,
                thumbUrl,
                embedUrl: dataEmbedUrl,
                watchUrl: dataWatchUrl || dataEmbedUrl,
                hubUrl: dataHubUrl,
                hubLabel: dataHubLabel,
                takeaway: dataTakeaway,
                displayTitle: cleanSummaryTitle,
                isGitHub: textLower.includes("github.com"),
                year: resolvedYear,
                publishedYear: resolvedYear,
                pushedYear: 0,
                effectiveYear: resolvedYear,
                ghStars: -1,
                impactStars: extractImpactStars(summaryText),
                isLegacy: resolvedYear > 0 && resolvedYear <= legacyMaxYear,
                isPlaylist,
                isNubenetes,
                isVendor,
                isCommunity,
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
            { key: "FRESH", group: "era", tier: "primary", label: freshLabel, urlAlias: "FRESH-2025-2026" },
            { key: "ACTIVE-CODE", group: "activity", tier: "primary", label: "Active Code" },
            { key: "HIDE-LEGACY", group: "legacy", tier: "primary", label: "Hide Legacy" },
            { key: "DE FACTO STANDARD", group: "maturity", tier: "primary", label: "De Facto Standard" },
            { key: "ENTERPRISE-STABLE", group: "maturity", tier: "primary", label: "Enterprise Stable" },
            { key: "EMERGING", group: "maturity", tier: "primary", label: "Emerging" },
            { key: "OFFICIAL-DOCS", group: "source", tier: "primary", label: "Official Docs" },
            { key: "GITHUB", group: "source", tier: "primary", label: "GitHub" },
            { key: "VIDEO", group: "source", tier: "primary", label: "Video / Talk" },
            { key: "ERA-MID", group: "era", tier: "secondary", label: `${midMinYear}–${midMaxYear}` },
            { key: "ERA-CLASSIC", group: "era", tier: "secondary", label: `Classic (≤${classicMaxYear})` },
            { key: "PERMISSIVE-FOSS", group: "license", tier: "secondary", label: "Permissive FOSS" },
            { key: "RESTRICTIVE-LIC", group: "license", tier: "secondary", label: "Restrictive License" },
            { key: "TOP-IMPACT", group: "quality", tier: "secondary", label: "5★ Essential" },
            { key: "HIGH-STARS", group: "quality", tier: "secondary", label: "1k+ ⭐" },
            { key: "ARCHITECT", group: "level", tier: "secondary", label: "Architect Level" },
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
            { key: "VENDOR", group: "channel", tier: "primary", label: "Official Vendor" },
            { key: "EXTERNAL", group: "channel", tier: "primary", label: "Community" },
            { key: "PLAYLIST", group: "format", tier: "primary", label: "Playlist" },
            { key: "PODCAST", group: "format", tier: "primary", label: "Podcast" },
            { key: "DEEP-DIVE", group: "format", tier: "primary", label: "Deep Dive" },
            { key: "SHORT", group: "format", tier: "primary", label: "Short" },
            { key: "SPANISH", group: "lang", tier: "primary", label: "Spanish" },
            { key: "AZURE", group: "cloud", tier: "secondary", label: "Azure" },
            { key: "AWS", group: "cloud", tier: "secondary", label: "AWS" },
            { key: "GCP", group: "cloud", tier: "secondary", label: "Google Cloud" },
            { key: "OPENSHIFT", group: "cloud", tier: "secondary", label: "OpenShift" },
            { key: "KUBERNETES", group: "cloud", tier: "secondary", label: "Kubernetes" },
            { key: "AI-MCP", group: "topic", tier: "secondary", label: "AI & MCP" },
            { key: "RAG-OKF", group: "topic", tier: "secondary", label: "RAG & OKF" },
            { key: "TERRAFORM-IAC", group: "topic", tier: "secondary", label: "Terraform & IaC" },
            { key: "GITOPS-CICD", group: "topic", tier: "secondary", label: "GitOps & CI/CD" },
            { key: "EBPF-OTEL", group: "topic", tier: "secondary", label: "eBPF & OTel" },
            { key: "FINOPS", group: "topic", tier: "secondary", label: "FinOps" },
            { key: "SECURITY", group: "topic", tier: "secondary", label: "Security & IAM" },
            { key: "KAFKA-DATA", group: "topic", tier: "secondary", label: "Kafka & Data" },
            { key: "CNCF", group: "topic", tier: "secondary", label: "CNCF" },
            { key: "SOVEREIGN-EU", group: "topic", tier: "secondary", label: "Sovereign EU" },
            { key: "ENGLISH", group: "lang", tier: "secondary", label: "English" }
        ];

        const ALL_FACETS = isVideoPage ? VIDEO_FACETS : RESOURCE_FACETS;
        const facetByKey = new Map();
        const urlKeyAliases = new Map();
        urlKeyAliases.set("FRESH-2025-2027", "FRESH");
        urlKeyAliases.set("FRESH-2025-2026", "FRESH");
        ALL_FACETS.forEach(f => {
            facetByKey.set(f.key, f);
            if (f.urlAlias) urlKeyAliases.set(f.urlAlias, f.key);
        });

        function matchesSingleFilter(item, filterKey) {
            if (isVideoPage) {
                if (filterKey === "NUBENETES") return Boolean(item.isNubenetes);
                if (filterKey === "VENDOR") return Boolean(item.isVendor);
                if (filterKey === "EXTERNAL") return Boolean(item.isCommunity);
                if (filterKey === "PLAYLIST") return Boolean(item.isPlaylist);
                if (filterKey === "PODCAST") return Boolean(item.isPodcast);
                if (filterKey === "DEEP-DIVE") return Boolean(item.isDeepDive);
                if (filterKey === "SHORT") return Boolean(item.isShort);
                if (filterKey === "SPANISH") return Boolean(item.isSpanish);
                if (filterKey === "ENGLISH") return !item.isSpanish;
                if (item.tagKeys && item.tagKeys.has(filterKey)) return true;
                if (filterKey === "AZURE") return /\b(azure|aks|avm|bicep|entra|foundry|aro)\b/.test(item.text);
                if (filterKey === "AWS") return /\b(aws|eks|fargate|bedrock|karpenter|cloudformation)\b/.test(item.text);
                if (filterKey === "GCP") return /\b(gcp|google cloud|gke|vertex ai|cloud run|gemini cloud assist)\b/.test(item.text);
                if (filterKey === "OPENSHIFT") return /\b(openshift|aro|ocp|hypershift|red hat|rhbk|ossm)\b/.test(item.text);
                if (filterKey === "KUBERNETES") return /\b(kubernetes|k8s|aks|eks|gke|helm|kubectl|kubecon|cncf|k3s|talos|rke2|nvke)\b/.test(item.text);
                if (filterKey === "TERRAFORM-IAC") return /\b(terraform|opentofu|bicep|avm|pulumi|crossplane|ansible|iac|infrastructure as code|azapi)\b/.test(item.text);
                if (filterKey === "GITOPS-CICD") return /\b(gitops|argocd|argo cd|flux|jenkins|github actions|tekton|ci\/cd|cicd|bitbucket pipelines)\b/.test(item.text);
                if (filterKey === "EBPF-OTEL") return /\b(ebpf|opentelemetry|otel|obi|cilium|grafana|alloy|prometheus|observability|datadog|slo|sli)\b/.test(item.text);
                if (filterKey === "FINOPS") return /\b(finops|kubecost|opencost|tco|rightsizing|cost optimization|pricing)\b/.test(item.text);
                if (filterKey === "SECURITY") return /\b(zero-trust|zero trust|oidc|oauth2|entra id|keycloak|sbom|cosign|sigstore|spiffe|spire|devsecops|kyverno|opa|rego|worm|passkeys|webauthn|confidential containers)\b/.test(item.text);
                if (filterKey === "KAFKA-DATA") return /\b(kafka|kraft|strimzi|debezium|pulsar|rabbitmq|nats|event streaming|postgresql)\b/.test(item.text);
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
                return item.tags.some(tag => tag.includes("[SOVEREIGN-EU]")) || /\b(sovereign|ens alto|secnumcloud|bsi c5|eu dora|dora compliance|dora regulation|dora resilience|dora financial|digital operational resilience|eu data act|gaia-x|arsys|gigas|alhambra|telefonica|stackscale|ovhcloud|scaleway|outscale|hetzner|ionos|stackit|exoscale|upcloud|aruba|seeweb|civo|cleura|elastx|nebius)\b/.test(item.text);
            }
            if (filterKey === "FRESH" || filterKey === "FRESH-2025-2026" || filterKey === "FRESH-2025-2027") {
                const ey = item.effectiveYear !== undefined ? item.effectiveYear : item.year;
                return ey >= freshMinYear;
            }
            if (filterKey === "ACTIVE-CODE") {
                return (item.pushedYear || 0) >= currentYear - 1;
            }
            if (filterKey === "ERA-MID") {
                const ey = item.effectiveYear !== undefined ? item.effectiveYear : item.year;
                return ey >= midMinYear && ey <= midMaxYear;
            }
            if (filterKey === "ERA-CLASSIC") {
                const ey = item.effectiveYear !== undefined ? item.effectiveYear : item.year;
                return ey > 0 && ey <= classicMaxYear;
            }
            if (filterKey === "PERMISSIVE-FOSS") {
                return item.licenseKind === "permissive";
            }
            if (filterKey === "RESTRICTIVE-LIC") {
                return item.licenseKind === "restrictive";
            }
            if (filterKey === "TOP-IMPACT") {
                return (item.impactStars || 0) >= 5;
            }
            if (filterKey === "HIGH-STARS") {
                return (item.ghStars || 0) >= 1000;
            }
            if (filterKey === "ARCHITECT") {
                return String(item.level || "").toLowerCase() === "architect" || item.tags.some(tag => tag.includes("ARCHITECT LEVEL"));
            }
            if (filterKey === "HIDE-LEGACY") {
                return !item.isLegacy;
            }
            if (filterKey === "GITHUB") {
                return item.isGitHub;
            }
            if (filterKey === "VIDEO") {
                return Boolean(item.isVideo);
            }
            if (filterKey === "CNCF") {
                return Boolean(item.cncfStatus) || item.tags.some(tag => tag.includes("CNCF")) || /\b(cncf|cloud native computing foundation)\b/.test(item.text);
            }
            if (filterKey === "OFFICIAL-DOCS") {
                return Boolean(item.isOfficialDocs) || OFFICIAL_HOSTS.some(host => (item.href || "").includes(host));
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
            if (f.key === "TOP-IMPACT" && c === targets.length) return false;
            if (isVideoPage && f.group === "channel" && c === targets.length) return false;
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
            ? `<div id="v2-more-pills" class="v2-more-pills" role="toolbar" focusgroup="toolbar wrap" aria-label="Additional filters" hidden>${secondaryPillsHtml}</div>`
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

        // Video-only chapter selector, Cards/List switcher, and Expand All button.
        // Strictly omitted on resource pages so resource filter UX and tests stay select-free.
        const chapterOrder = [];
        const chapterCounts = new Map();
        if (isVideoPage) {
            targets.forEach(t => {
                const sec = t.sectionTitle || "";
                if (!sec) return;
                if (!chapterCounts.has(sec)) {
                    chapterOrder.push(sec);
                    chapterCounts.set(sec, 0);
                }
                chapterCounts.set(sec, chapterCounts.get(sec) + 1);
            });
        }
        const chapterSlug = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
        const chapterSlugToTitle = new Map();
        chapterOrder.forEach(ch => chapterSlugToTitle.set(chapterSlug(ch), ch));

        const subtopicSelectHtml = (isVideoPage && chapterOrder.length >= 2)
            ? `<select class="v2-subtopic-select" aria-label="Filter by chapter">
                    <option value="all">All ${chapterOrder.length} Chapters (${targets.length})</option>
                    ${chapterOrder.map(ch => `<option value="${escapeHtml(chapterSlug(ch))}">${escapeHtml(ch)} (${chapterCounts.get(ch)})</option>`).join("")}
                </select>`
            : "";

        const videoViewGroupHtml = isVideoPage
            ? `<div class="v2-view-group" role="group" aria-label="Video display mode">
                    <button type="button" class="v2-view-btn" data-video-view="list" aria-pressed="true">List</button>
                    <button type="button" class="v2-view-btn" data-video-view="cards" aria-pressed="false">Cards</button>
                </div>`
            : "";

        const expandToggleHtml = isVideoPage
            ? `<button type="button" class="v2-expand-toggle" aria-pressed="false">Expand all</button>`
            : "";

        const dslPopoverHtml = isVideoPage ? "" : `
            <div id="v2-dsl-popover" class="v2-dsl-popover" popover>
                <div class="v2-dsl-popover__head"><strong>Query Operators</strong><span>Click to append</span></div>
                <div class="v2-dsl-popover__chips">
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="last:1y">last:1y</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="last:3y">last:3y</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="last:4y">last:4y</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="year:${midMinYear}-${midMaxYear}">year:${midMinYear}-${midMaxYear}</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="pub:${midMinYear}-${midMaxYear}">pub:${midMinYear}-${midMaxYear}</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="year:<=${classicMaxYear}">year:&lt;=${classicMaxYear}</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="pushed:12m">pushed:12m</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="stars:>=1k">stars:&gt;=1k</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="license:permissive">license:permissive</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="cncf:graduated">cncf:graduated</button>
                    <button type="button" class="v2-dsl-chip" data-dsl-insert="-legacy">-legacy</button>
                </div>
                <p class="v2-dsl-popover__note">Supports <code>last:Ny</code>, ranges <code>2021-2024</code> / <code>2021..2024</code> / <code>2023..</code>, phrases <code>"service mesh"</code>, and exclusions <code>-word</code>.</p>
            </div>
        `;

        // Build dynamic year options & undated count for the <select>-free Years popover picker.
        const pageYearCounts = new Map();
        let pageUndatedCount = 0;
        let hasPagePushData = false;
        targets.forEach(item => {
            const ey = item.effectiveYear !== undefined ? item.effectiveYear : (item.year || 0);
            if (ey > 0) pageYearCounts.set(ey, (pageYearCounts.get(ey) || 0) + 1);
            else pageUndatedCount++;
            if ((item.pushedYear || 0) > 0) hasPagePushData = true;
        });
        const distinctYears = Array.from(pageYearCounts.keys()).sort((a, b) => b - a);
        const showYearsBtn = distinctYears.length >= 1;
        const yearsExactChipsHtml = distinctYears.length >= 2
            ? `<div class="v2-years-section">
                    <span class="v2-years-sec-label">Single Year</span>
                    <div class="v2-years-chips">
                        ${distinctYears.slice(0, 10).map(yr => `<button type="button" class="v2-years-exact" data-yr-exact="${yr}" aria-pressed="false">${yr} <small>${pageYearCounts.get(yr)}</small></button>`).join("")}
                    </div>
                </div>`
            : "";
        const yearsModeHtml = (!isVideoPage && (hasPagePushData || distinctYears.length >= 1))
            ? `<div class="v2-years-section">
                    <span class="v2-years-sec-label">Date Basis</span>
                    <div class="v2-years-chips" role="group" aria-label="Year comparison basis">
                        <button type="button" class="v2-years-mode" data-yr-mode="eff" aria-pressed="true">Effective (Pub/Push)</button>
                        <button type="button" class="v2-years-mode" data-yr-mode="pub" aria-pressed="false">Published Only</button>
                        ${hasPagePushData ? `<button type="button" class="v2-years-mode" data-yr-mode="push" aria-pressed="false">GitHub Push</button>` : ""}
                    </div>
                    <button type="button" id="v2-year-inc-undated" class="v2-years-toggle" aria-pressed="false">Include Undated</button>
                </div>`
            : "";
        const yearsBtnHtml = showYearsBtn
            ? `<button type="button" id="v2-years-btn" class="v2-years-btn" popovertarget="v2-years-popover" aria-haspopup="dialog">📅 <span class="v2-years-btn__label">Years: All</span> <span aria-hidden="true">▾</span></button>`
            : "";
        const yearsPopoverHtml = showYearsBtn
            ? `<div id="v2-years-popover" class="v2-years-popover" popover>
                    <div class="v2-years-section">
                        <div class="v2-years-head"><strong>Time Horizon</strong><button type="button" id="v2-year-clear" class="v2-years-clear">Clear</button></div>
                        <div class="v2-years-chips">
                            <button type="button" class="v2-years-preset" data-yr-preset="all" aria-pressed="true">All Years</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="0y" aria-pressed="false">${currentYear} Only</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="1y" aria-pressed="false">Last 1y (${currentYear - 1}–${currentYear})</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="2y" aria-pressed="false">Last 2y (${currentYear - 2}–${currentYear})</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="3y" aria-pressed="false">Last 3y (${currentYear - 3}–${currentYear})</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="4y" aria-pressed="false">Last 4y (${currentYear - 4}–${currentYear})</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="5y" aria-pressed="false">Last 5y (${currentYear - 5}–${currentYear})</button>
                            <button type="button" class="v2-years-preset" data-yr-preset="classic" aria-pressed="false">&le; ${classicMaxYear}</button>
                            ${pageUndatedCount > 0 ? `<button type="button" class="v2-years-preset" data-yr-preset="undated" aria-pressed="false">Only Undated (${pageUndatedCount})</button>` : ""}
                        </div>
                    </div>
                    <div class="v2-years-section">
                        <span class="v2-years-sec-label">Custom Year Range</span>
                        <div class="v2-years-range">
                            <input type="number" id="v2-year-min" class="v2-year-num" min="1995" max="2035" placeholder="From (e.g. 2021)" aria-label="From year" />
                            <span aria-hidden="true">–</span>
                            <input type="number" id="v2-year-max" class="v2-year-num" min="1995" max="2035" placeholder="To (e.g. 2024)" aria-label="To year" />
                        </div>
                    </div>
                    ${yearsExactChipsHtml}
                    ${yearsModeHtml}
                </div>`
            : "";

        const dslHelpBtnHtml = isVideoPage ? "" : `<button type="button" class="v2-dsl-help-btn" popovertarget="v2-dsl-popover" aria-label="Search syntax and operators" title="Query operators: last:, year:, pub:, pushed:, stars:, license:, cncf:, -exclude">?</button>`;
        const exploreGlobalLinkHtml = isVideoPage ? "" : `<a href="/explore/" class="v2-explore-global-link">🔎 Explore all →</a>`;

        const filterContainer = document.createElement("section");
        filterContainer.className = "v2-filter-container";
        filterContainer.setAttribute("aria-label", isVideoPage ? "Video filters" : "Resource filters");
        filterContainer.innerHTML = `
            <div class="v2-filter-top">
                <div class="v2-search-wrapper">
                    <label for="v2-search-input" class="visually-hidden">${isVideoPage ? "Search videos on this page" : "Search resources on this page"}</label>
                    <input id="v2-search-input" name="q" type="search" class="v2-search-input" placeholder="${isVideoPage ? "Search videos (e.g. azure mcp, kafka, sre)..." : "Search or filter (e.g. rbac last:3y license:permissive)..."}" autocomplete="off" />
                    <kbd class="v2-shortcut-hint" aria-hidden="true">/</kbd>
                    <button type="button" class="v2-search-clear" hidden aria-label="Clear search">&times;</button>
                    ${dslHelpBtnHtml}
                </div>
                ${dslPopoverHtml}
                ${subtopicSelectHtml}
                ${sortGroupHtml}
                ${videoViewGroupHtml}
            </div>
            <div class="v2-tag-pills" role="toolbar" focusgroup="toolbar wrap" aria-label="${isVideoPage ? "Filter by channel, format, or language" : "Filter by maturity, source, or freshness"}">
                <button type="button" class="v2-pill active" data-filter="all" data-group="all" data-tier="primary" aria-pressed="true"><span class="v2-pill-label">All</span><span class="v2-pill-count">${targets.length}</span></button>
                ${yearsBtnHtml}
                ${primaryPillsHtml}
                ${moreToggleHtml}
            </div>
            ${yearsPopoverHtml}
            ${moreDrawerHtml}
            <div class="v2-filter-stats">
                <span class="v2-stats-summary" role="status" aria-live="polite" aria-atomic="true">
                    Showing <strong class="v2-visible-count">${targets.length}</strong> of <strong class="v2-total-count">${targets.length}</strong> ${isVideoPage ? "videos" : "resources"}
                </span>
                <span class="v2-no-results" hidden>No ${isVideoPage ? "videos" : "resources"} match your active filters.</span>
                <div class="v2-stats-actions">
                    ${exploreGlobalLinkHtml}
                    ${expandToggleHtml}
                    ${flatToggleHtml}
                    <button type="button" class="v2-reset-btn" hidden>Reset filters</button>
                </div>
            </div>
            <div class="nb-search-rescue-host"></div>
        `;

        // Insert directly after .v2-resources-start (if present), else after the main H1.
        if (resourcesStart && resourcesStart.parentNode) {
            resourcesStart.parentNode.insertBefore(filterContainer, resourcesStart.nextSibling);
        } else if (h1 && h1.nextSibling) {
            h1.parentNode.insertBefore(filterContainer, h1.nextSibling);
        } else {
            contentArea.insertBefore(filterContainer, contentArea.firstChild);
        }

        const searchInput = filterContainer.querySelector(".v2-search-input");
        const searchClear = filterContainer.querySelector(".v2-search-clear");
        const subtopicSelect = filterContainer.querySelector(".v2-subtopic-select");
        const sortToolbar = filterContainer.querySelector(".v2-segmented");
        const pillToolbar = filterContainer.querySelector(".v2-tag-pills");
        const sortButtons = Array.from(filterContainer.querySelectorAll(".v2-seg-btn"));
        const viewButtons = Array.from(filterContainer.querySelectorAll(".v2-view-btn"));
        const expandToggle = filterContainer.querySelector(".v2-expand-toggle");
        const pills = Array.from(filterContainer.querySelectorAll(".v2-pill"));
        const allPill = pills.find(p => p.getAttribute("data-filter") === "all");
        const moreBtn = filterContainer.querySelector(".v2-more-btn");
        const moreBadge = filterContainer.querySelector(".v2-more-badge");
        const moreDrawer = filterContainer.querySelector(".v2-more-pills");
        const visibleCountSpan = filterContainer.querySelector(".v2-visible-count");
        const noResultsSpan = filterContainer.querySelector(".v2-no-results");
        const flatToggle = filterContainer.querySelector(".v2-flat-toggle");
        const resetBtn = filterContainer.querySelector(".v2-reset-btn");
        const rescueHost = filterContainer.querySelector(".nb-search-rescue-host");
        const exploreGlobalLink = filterContainer.querySelector(".v2-explore-global-link");
        const dslChips = Array.from(filterContainer.querySelectorAll(".v2-dsl-chip"));
        const yearsBtn = filterContainer.querySelector("#v2-years-btn");
        const yearsBtnLabel = filterContainer.querySelector(".v2-years-btn__label");
        const yearsPopover = filterContainer.querySelector("#v2-years-popover");
        const yearMinInput = filterContainer.querySelector("#v2-year-min");
        const yearMaxInput = filterContainer.querySelector("#v2-year-max");
        const yearClearBtn = filterContainer.querySelector("#v2-year-clear");
        const yearPresetBtns = Array.from(filterContainer.querySelectorAll(".v2-years-preset"));
        const yearExactBtns = Array.from(filterContainer.querySelectorAll(".v2-years-exact"));
        const yearModeBtns = Array.from(filterContainer.querySelectorAll(".v2-years-mode"));
        const yearIncUndatedBtn = filterContainer.querySelector("#v2-year-inc-undated");
        const shareCtrl = mountShareViewControl(resetBtn);

        const awesomeGrid = contentArea.querySelector(".awesome-grid");
        const awesomeCardMeta = awesomeGrid
            ? Array.from(awesomeGrid.querySelectorAll(".awesome-card")).map(card => {
                const href = card.getAttribute("href") || "";
                const secId = (href.startsWith("#") && href.length > 1) ? href.slice(1) : "";
                const headingEl = secId ? document.getElementById(secId) : null;
                const countEl = card.querySelector(".awesome-card__count");
                const origCount = countEl ? (countEl.textContent || "") : "";
                card.addEventListener("click", () => {
                    if (flatView && typeof filterContainer.__exitFlatView === "function") {
                        filterContainer.__exitFlatView();
                    }
                });
                return { card, headingEl, countEl, origCount };
            })
            : [];

        setupToolbarRovingTabindex(sortToolbar);
        setupToolbarRovingTabindex(pillToolbar);
        setupToolbarRovingTabindex(moreDrawer);

        const activeFilters = new Set();
        let searchText = "";
        let activeChapter = "all";
        let activeSort = "default";
        let videoView = "list";
        let yearMin = 0;
        let yearMax = 0;
        let yearMode = "eff";
        let yearOnlyUndated = false;
        let yearIncludeUndated = false;

        function hasYearFilter() {
            return yearOnlyUndated || yearMin > 0 || yearMax > 0;
        }

        function getItemYearForMode(item, mode) {
            if (mode === "pub") return item.publishedYear !== undefined ? (item.publishedYear || 0) : (item.year || 0);
            if (mode === "push") return item.pushedYear || 0;
            return item.effectiveYear !== undefined ? (item.effectiveYear || 0) : (item.year || 0);
        }

        function matchesYearRangeState(item) {
            if (!hasYearFilter()) return true;
            const yr = getItemYearForMode(item, yearMode);
            if (yearOnlyUndated) return !yr || yr <= 0;
            if (!yr || yr <= 0) return Boolean(yearIncludeUndated);
            const lo = (yearMin > 0 && yearMax > 0) ? Math.min(yearMin, yearMax) : yearMin;
            const hi = (yearMin > 0 && yearMax > 0) ? Math.max(yearMin, yearMax) : yearMax;
            if (lo > 0 && yr < lo) return false;
            if (hi > 0 && yr > hi) return false;
            return true;
        }

        function formatYearsBtnLabel() {
            if (!hasYearFilter()) return "Years: All";
            const suffix = yearMode === "pub" ? " (Pub)" : (yearMode === "push" ? " (Push)" : "");
            if (yearOnlyUndated) return `Years: Undated${suffix}`;
            const lo = (yearMin > 0 && yearMax > 0) ? Math.min(yearMin, yearMax) : yearMin;
            const hi = (yearMin > 0 && yearMax > 0) ? Math.max(yearMin, yearMax) : yearMax;
            if (lo === currentYear && hi === currentYear) return `This Year (${currentYear})${suffix}`;
            if (hi === currentYear && lo >= currentYear - 5 && lo < currentYear) {
                return `Last ${currentYear - lo}y (${lo}–${currentYear})${suffix}`;
            }
            if (lo > 0 && hi > 0 && lo === hi) return `Year: ${lo}${suffix}`;
            if (lo > 0 && hi > 0) return `${lo}–${hi}${suffix}`;
            if (lo > 0) return `≥ ${lo}${suffix}`;
            return `≤ ${hi}${suffix}`;
        }

        function syncYearsUi() {
            const active = hasYearFilter();
            if (yearsBtn) yearsBtn.classList.toggle("is-active", active);
            if (yearsBtnLabel) yearsBtnLabel.textContent = formatYearsBtnLabel();
            if (yearMinInput && String(yearMinInput.value || "") !== (yearMin > 0 ? String(yearMin) : "")) {
                yearMinInput.value = yearMin > 0 ? String(yearMin) : "";
            }
            if (yearMaxInput && String(yearMaxInput.value || "") !== (yearMax > 0 ? String(yearMax) : "")) {
                yearMaxInput.value = yearMax > 0 ? String(yearMax) : "";
            }
            const lo = (yearMin > 0 && yearMax > 0) ? Math.min(yearMin, yearMax) : yearMin;
            const hi = (yearMin > 0 && yearMax > 0) ? Math.max(yearMin, yearMax) : yearMax;
            yearPresetBtns.forEach(b => {
                const pk = b.getAttribute("data-yr-preset") || "all";
                let match = false;
                if (pk === "all") match = !active;
                else if (pk === "undated") match = yearOnlyUndated;
                else if (pk === "classic") match = !yearOnlyUndated && lo === 0 && hi === classicMaxYear;
                else if (pk === "0y") match = !yearOnlyUndated && lo === currentYear && hi === currentYear;
                else {
                    const rm = pk.match(/^(\d+)y$/);
                    if (rm) match = !yearOnlyUndated && lo === currentYear - parseInt(rm[1], 10) && hi === currentYear;
                }
                b.setAttribute("aria-pressed", String(match));
            });
            yearExactBtns.forEach(b => {
                const yr = parseInt(b.getAttribute("data-yr-exact") || "0", 10);
                b.setAttribute("aria-pressed", String(!yearOnlyUndated && lo === yr && hi === yr));
            });
            yearModeBtns.forEach(b => {
                b.setAttribute("aria-pressed", String((b.getAttribute("data-yr-mode") || "eff") === yearMode));
            });
            if (yearIncUndatedBtn) {
                yearIncUndatedBtn.setAttribute("aria-pressed", String(yearIncludeUndated));
            }
        }

        function resetYearState() {
            yearMin = 0;
            yearMax = 0;
            yearMode = "eff";
            yearOnlyUndated = false;
            yearIncludeUndated = false;
            if (yearMinInput) yearMinInput.value = "";
            if (yearMaxInput) yearMaxInput.value = "";
            syncYearsUi();
        }
        let allExpanded = false;
        let flatView = false;
        let flatWrapEl = null;
        let cardsWrapEl = null;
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
            const chapterTitle = activeChapter !== "all" ? (chapterSlugToTitle.get(activeChapter) || "") : "";
            const inChapter = (item) => !chapterTitle || item.sectionTitle === chapterTitle;
            const parsedQ = parseQueryDSL(searchText);
            let searchMatchCount = 0;
            targets.forEach(item => {
                if (inChapter(item) && matchesYearRangeState(item) && matchesParsedQuery(item, parsedQ)) searchMatchCount++;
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
                    if (!inChapter(item)) return;
                    if (!matchesYearRangeState(item)) return;
                    if (!matchesParsedQuery(item, parsedQ)) return;
                    if (!matchesGroupedFilters(item, groupMap, group)) return;
                    if (matchesSingleFilter(item, key)) count++;
                });
                const cntEl = pill.querySelector(".v2-pill-count");
                if (cntEl) cntEl.textContent = String(count);
                pill.classList.toggle("v2-pill--zero", count === 0 && !activeFilters.has(key));
            });
        }

        function syncVideoViewButtons() {
            viewButtons.forEach(btn => {
                btn.setAttribute("aria-pressed", String(btn.getAttribute("data-video-view") === videoView));
            });
            if (expandToggle) {
                expandToggle.hidden = videoView === "cards";
                expandToggle.setAttribute("aria-pressed", String(allExpanded));
                expandToggle.textContent = allExpanded ? "Collapse all" : "Expand all";
            }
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
                if (isVideoPage && activeChapter !== "all") {
                    url.searchParams.set("sec", activeChapter);
                } else {
                    url.searchParams.delete("sec");
                }
                if (isVideoPage && videoView === "cards") {
                    url.searchParams.set("view", "cards");
                } else {
                    url.searchParams.delete("view");
                }
                if (flatView && activeSort !== "default" && canFlatten) {
                    url.searchParams.set("flat", "1");
                } else {
                    url.searchParams.delete("flat");
                }
                url.searchParams.delete("last");
                if (yearMin > 0 && !yearOnlyUndated) url.searchParams.set("y1", String(yearMin));
                else url.searchParams.delete("y1");
                if (yearMax > 0 && !yearOnlyUndated) url.searchParams.set("y2", String(yearMax));
                else url.searchParams.delete("y2");
                if (yearMode !== "eff") url.searchParams.set("ymode", yearMode);
                else url.searchParams.delete("ymode");
                if (yearOnlyUndated) url.searchParams.set("undated", "only");
                else if (yearIncludeUndated) url.searchParams.set("undated", "1");
                else url.searchParams.delete("undated");
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore history restrictions in sandboxed/file contexts.
            }
        }

        function clearVideoCardsView() {
            if (cardsWrapEl && cardsWrapEl.parentNode) {
                cardsWrapEl.parentNode.removeChild(cardsWrapEl);
            }
            cardsWrapEl = null;
            contentArea.querySelectorAll(".v2-cards-origin-hidden").forEach(el => {
                el.classList.remove("v2-cards-origin-hidden");
            });
        }

        function renderVideoCardsView(matchedItems) {
            clearVideoCardsView();
            if (!isVideoPage || videoView !== "cards") return;

            let sib = filterContainer.nextElementSibling;
            while (sib) {
                sib.classList.add("v2-cards-origin-hidden");
                sib = sib.nextElementSibling;
            }

            const wrap = document.createElement("div");
            wrap.className = "v2-video-cards-wrap";

            const ordered = activeSort === "default"
                ? matchedItems.slice()
                : matchedItems.slice().sort(compareVideos);

            const groups = new Map();
            ordered.forEach(item => {
                const key = activeSort === "default" ? (item.sectionTitle || "Videos") : "Sorted Results";
                if (!groups.has(key)) groups.set(key, []);
                groups.get(key).push(item);
            });

            groups.forEach((items, chTitle) => {
                const chHeading = document.createElement("h2");
                chHeading.className = "nb-vid-card-chapter";
                chHeading.textContent = `${chTitle} (${items.length})`;
                wrap.appendChild(chHeading);

                const grid = document.createElement("div");
                grid.className = "nb-vid-card-grid";

                items.forEach(item => {
                    const card = document.createElement("article");
                    card.className = "nb-vid-card";

                    const mediaBtn = document.createElement("button");
                    mediaBtn.type = "button";
                    mediaBtn.className = "nb-vid-card__media v2-inline-watch";
                    mediaBtn.setAttribute("data-yt-embed", item.embedUrl || "");
                    mediaBtn.setAttribute("data-yt-raw", item.watchUrl || item.embedUrl || "");
                    mediaBtn.setAttribute("data-yt-title", item.displayTitle || "YouTube Video");
                    mediaBtn.setAttribute("data-yt-short", item.isShort ? "1" : "0");
                    mediaBtn.setAttribute("aria-label", `Play ${item.displayTitle || "video"}`);

                    if (item.thumbUrl) {
                        const img = document.createElement("img");
                        img.className = "nb-vid-card__thumb";
                        img.setAttribute("src", item.thumbUrl);
                        img.setAttribute("alt", item.displayTitle || "Video thumbnail");
                        img.setAttribute("loading", "lazy");
                        img.setAttribute("decoding", "async");
                        mediaBtn.appendChild(img);
                    }
                    const badge = document.createElement("span");
                    badge.className = "nb-vid-card__badge";
                    badge.textContent = item.isPlaylist ? "📚 PLAYLIST" : (item.isPodcast ? "🎙️ PODCAST" : (item.isShort ? "⚡ SHORT" : "🎬 DEEP DIVE"));
                    mediaBtn.appendChild(badge);
                    const play = document.createElement("span");
                    play.className = "nb-vid-card__play";
                    play.setAttribute("aria-hidden", "true");
                    play.textContent = "▶";
                    mediaBtn.appendChild(play);
                    card.appendChild(mediaBtn);

                    const titleEl = document.createElement("h3");
                    titleEl.className = "nb-vid-card__title";
                    titleEl.textContent = item.displayTitle || "Curated Video";
                    card.appendChild(titleEl);

                    if (item.takeaway) {
                        const descEl = document.createElement("p");
                        descEl.className = "nb-vid-card__desc";
                        descEl.textContent = item.takeaway;
                        card.appendChild(descEl);
                    }

                    if (item.tagPairs && item.tagPairs.length > 0) {
                        const tagRow = document.createElement("div");
                        tagRow.className = "nb-vid-card__tags";
                        item.tagPairs.slice(0, 5).forEach(tp => {
                            const sp = document.createElement("span");
                            sp.className = "md-tag";
                            if (tp.key) sp.setAttribute("data-vtag", tp.key);
                            sp.textContent = tp.label;
                            tagRow.appendChild(sp);
                        });
                        card.appendChild(tagRow);
                    }

                    const foot = document.createElement("footer");
                    foot.className = "nb-vid-card__footer";

                    if (item.anchorId) {
                        const sumBtn = document.createElement("button");
                        sumBtn.type = "button";
                        sumBtn.className = "nb-vid-card__btn";
                        sumBtn.textContent = "📖 Details";
                        sumBtn.addEventListener("click", () => {
                            videoView = "list";
                            clearVideoCardsView();
                            syncVideoViewButtons();
                            updateFilters(true);
                            item.element.open = true;
                            if (typeof item.element.scrollIntoView === "function") {
                                item.element.scrollIntoView({ behavior: "smooth", block: "center" });
                            }
                        });
                        foot.appendChild(sumBtn);
                    }

                    if (item.hubUrl) {
                        const hubA = document.createElement("a");
                        hubA.className = "nb-vid-card__btn";
                        hubA.setAttribute("href", item.hubUrl);
                        hubA.textContent = `📂 ${item.hubLabel || "Hub"} →`;
                        foot.appendChild(hubA);
                    }

                    if (item.watchUrl) {
                        const ytA = document.createElement("a");
                        ytA.className = "nb-vid-card__btn";
                        ytA.setAttribute("href", item.watchUrl);
                        ytA.setAttribute("target", "_blank");
                        ytA.setAttribute("rel", "noopener noreferrer");
                        ytA.textContent = "YouTube ↗";
                        foot.appendChild(ytA);
                    }

                    card.appendChild(foot);
                    grid.appendChild(card);
                });
                wrap.appendChild(grid);
            });

            if (filterContainer.nextSibling) {
                filterContainer.parentNode.insertBefore(wrap, filterContainer.nextSibling);
            } else {
                filterContainer.parentNode.appendChild(wrap);
            }
            cardsWrapEl = wrap;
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
                    if (typeof ul.moveBefore === "function") {
                        sorted.forEach(m => ul.moveBefore(m.element, null));
                        existingNonTargets.forEach(c => ul.moveBefore(c, null));
                    } else if (typeof ul.replaceChildren === "function") {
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
            const parsedQ = parseQueryDSL(searchText);
            const chapterTitle = activeChapter !== "all" ? (chapterSlugToTitle.get(activeChapter) || "") : "";
            const matchedItems = [];

            targets.forEach(item => {
                const matchesSearch = matchesParsedQuery(item, parsedQ);
                const matchesYear = matchesYearRangeState(item);
                const matchesAllGroups = matchesGroupedFilters(item, groupMap, null);
                const matchesChapter = !chapterTitle || item.sectionTitle === chapterTitle;

                if (matchesSearch && matchesYear && matchesAllGroups && matchesChapter) {
                    item.element.classList.remove("v2-filtered-hidden");
                    if (item.anchorEl) item.anchorEl.classList.remove("v2-filtered-hidden");
                    matchedItems.push(item);
                } else {
                    item.element.classList.add("v2-filtered-hidden");
                    if (item.anchorEl) item.anchorEl.classList.add("v2-filtered-hidden");
                }
            });

            if (exploreGlobalLink) {
                const params = new URLSearchParams();
                if (searchText) params.set("q", searchText);
                const slug = pathname.replace(/^\/+|\/+$/g, "");
                if (slug && !slug.includes("/")) params.set("cat", slug);
                if (yearMin > 0 && !yearOnlyUndated) params.set("y1", String(yearMin));
                if (yearMax > 0 && !yearOnlyUndated) params.set("y2", String(yearMax));
                if (yearMode !== "eff") params.set("ymode", yearMode);
                if (yearOnlyUndated) params.set("undated", "only");
                else if (yearIncludeUndated) params.set("undated", "1");
                const qs = params.toString();
                exploreGlobalLink.setAttribute("href", qs ? `/explore/?${qs}` : "/explore/");
            }

            const visibleCount = matchedItems.length;
            updatePillCounts(groupMap);

            // Auto-expand archive blocks when search matches inside them, or hide empty archive blocks.
            const hasActiveQuery = Boolean(searchText) || activeFilters.size > 0 || activeChapter !== "all" || hasYearFilter();
            const scopedArchives = [];
            if (resourcesStart) {
                let asib = filterContainer.nextElementSibling;
                while (asib) {
                    if (asib.matches && asib.matches("details.archive")) scopedArchives.push(asib);
                    if (asib.querySelectorAll) scopedArchives.push(...Array.from(asib.querySelectorAll("details.archive")));
                    asib = asib.nextElementSibling;
                }
            } else {
                scopedArchives.push(...Array.from(contentArea.querySelectorAll("details.archive")));
            }
            scopedArchives.forEach(archiveEl => {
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
            // When .v2-resources-start is present, inspect only headings AFTER filterContainer so
            // blueprint headings and tables above the filter bar are never hidden.
            const targetSet = new Set(targets.map(t => t.element));
            [4, 3, 2].forEach(level => {
                const stopTags = new Set();
                for (let lv = 1; lv <= level; lv++) stopTags.add(`H${lv}`);
                const headingsToCheck = [];
                if (resourcesStart) {
                    let hsib = filterContainer.nextElementSibling;
                    while (hsib) {
                        if (hsib.tagName === `H${level}`) headingsToCheck.push(hsib);
                        hsib = hsib.nextElementSibling;
                    }
                } else {
                    headingsToCheck.push(...Array.from(contentArea.querySelectorAll(`h${level}`)));
                }
                headingsToCheck.forEach(heading => {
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
            renderVideoCardsView(matchedItems);

            const hasActiveState = activeFilters.size > 0 || Boolean(searchText) || activeChapter !== "all" || activeSort !== "default" || flatView || videoView === "cards" || hasYearFilter();

            if (awesomeGrid && awesomeCardMeta.length > 0) {
                if (flatView && activeSort !== "default") {
                    awesomeGrid.classList.add("v2-filtered-hidden");
                } else {
                    awesomeCardMeta.forEach(cm => {
                        if (!cm.headingEl) return;
                        let visInSec = 0;
                        let cur = cm.headingEl.nextElementSibling;
                        while (cur && cur.tagName !== "H1" && cur.tagName !== "H2") {
                            if (targetSet.has(cur)) {
                                if (!cur.classList.contains("v2-filtered-hidden")) visInSec++;
                            } else if (cur.querySelectorAll) {
                                cur.querySelectorAll("li, details.note").forEach(el => {
                                    if (targetSet.has(el) && !el.classList.contains("v2-filtered-hidden")) visInSec++;
                                });
                            }
                            cur = cur.nextElementSibling;
                        }
                        if (cm.countEl) cm.countEl.textContent = hasActiveState ? String(visInSec) : cm.origCount;
                        cm.card.classList.toggle("is-zero", Boolean(hasActiveState && visInSec === 0));
                        cm.card.classList.toggle("v2-filtered-hidden", Boolean(searchText && visInSec === 0));
                    });
                    awesomeGrid.classList.toggle("v2-filtered-hidden", visibleCount === 0);
                }
            }

            if (resetBtn) {
                resetBtn.hidden = !hasActiveState;
            }
            shareCtrl.sync(hasActiveState);
            syncSearchRescue(rescueHost, searchInput ? searchInput.value : searchText, visibleCount, "hub");

            // Debounce live-region count announcements to avoid screen-reader spam while typing.
            clearTimeout(liveDebounceTimer);
            liveDebounceTimer = setTimeout(() => {
                visibleCountSpan.textContent = String(visibleCount);
                noResultsSpan.hidden = visibleCount !== 0;
            }, 150);

            if (typeof window.__nbSyncPageToc === "function") {
                window.__nbSyncPageToc();
            }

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
        const initSec = (initialParams.get("sec") || "").trim();
        const initView = (initialParams.get("view") || "").trim();
        const initLast = (initialParams.get("last") || "").trim().toLowerCase();
        const initY1 = parseInt(initialParams.get("y1") || "0", 10) || 0;
        const initY2 = parseInt(initialParams.get("y2") || "0", 10) || 0;
        const initYMode = (initialParams.get("ymode") || "").trim().toLowerCase();
        const initUndated = (initialParams.get("undated") || "").trim().toLowerCase();

        if (initLast) {
            if (initLast === "this" || initLast === "0y") {
                yearMin = currentYear;
                yearMax = currentYear;
            } else {
                const lm = initLast.match(/^(\d{1,2})y$/);
                if (lm) {
                    yearMin = currentYear - parseInt(lm[1], 10);
                    yearMax = currentYear;
                }
            }
        }
        if (initY1 >= 1990 && initY1 <= 2100) yearMin = initY1;
        if (initY2 >= 1990 && initY2 <= 2100) yearMax = initY2;
        if (initYMode === "pub" || initYMode === "push" || initYMode === "eff") yearMode = initYMode;
        if (initUndated === "only") yearOnlyUndated = true;
        else if (initUndated === "1" || initUndated === "true") yearIncludeUndated = true;
        syncYearsUi();

        if (initQ) {
            searchInput.value = initQ;
            searchText = initQ.toLowerCase();
            searchClear.hidden = false;
        }
        if (isVideoPage && initSec && chapterSlugToTitle.has(initSec)) {
            activeChapter = initSec;
            if (subtopicSelect) subtopicSelect.value = initSec;
        }
        if (isVideoPage && initView === "cards") {
            videoView = "cards";
            syncVideoViewButtons();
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
        if (initQ || activeFilters.size > 0 || activeChapter !== "all" || flatView || videoView === "cards" || hasYearFilter()) {
            updateFilters(false);
        }

        if (subtopicSelect) {
            subtopicSelect.addEventListener("change", function () {
                activeChapter = this.value || "all";
                updateFilters();
            });
        }

        viewButtons.forEach(btn => {
            btn.addEventListener("click", function () {
                const nextView = this.getAttribute("data-video-view") || "list";
                if (nextView === videoView) return;
                videoView = nextView;
                if (videoView !== "cards") clearVideoCardsView();
                syncVideoViewButtons();
                updateFilters();
            });
        });

        if (expandToggle) {
            expandToggle.addEventListener("click", function () {
                allExpanded = !allExpanded;
                targets.forEach(item => {
                    if (item.type === "details" && !item.element.classList.contains("v2-filtered-hidden")) {
                        item.element.open = allExpanded;
                    }
                });
                syncVideoViewButtons();
            });
        }

        filterContainer.__exitCardsView = function () {
            if (videoView === "cards") {
                videoView = "list";
                clearVideoCardsView();
                syncVideoViewButtons();
                updateFilters(false);
            }
        };

        filterContainer.__exitFlatView = function () {
            if (flatView) {
                flatView = false;
                clearFlatView();
                syncSortButtons();
                updateFilters(false);
            }
        };

        searchInput.addEventListener("input", function (e) {
            searchText = e.target.value.toLowerCase().trim();
            searchClear.hidden = !searchText;
            updateFilters();
        });

        searchInput.addEventListener("keydown", function (e) {
            if (e.key === "Escape" && searchInput.value) {
                e.preventDefault();
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                updateFilters();
            }
        });

        searchClear.addEventListener("click", function () {
            searchInput.value = "";
            searchText = "";
            searchClear.hidden = true;
            updateFilters();
            searchInput.focus();
        });

        dslChips.forEach(chip => {
            chip.addEventListener("click", function () {
                const snippet = (this.getAttribute("data-dsl-insert") || "").trim();
                if (!snippet) return;
                const cur = (searchInput.value || "").trim();
                const tokens = cur ? cur.split(/\s+/) : [];
                if (!tokens.includes(snippet)) tokens.push(snippet);
                searchInput.value = tokens.join(" ");
                searchText = searchInput.value.toLowerCase().trim();
                searchClear.hidden = !searchText;
                const pop = filterContainer.querySelector("#v2-dsl-popover");
                if (pop && typeof pop.hidePopover === "function") {
                    try { pop.hidePopover(); } catch (_) {}
                }
                updateFilters();
                searchInput.focus();
            });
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

        const closeYearsPopover = () => {
            if (yearsPopover && typeof yearsPopover.hidePopover === "function") {
                try { yearsPopover.hidePopover(); } catch (_) {}
            }
        };

        yearPresetBtns.forEach(btn => {
            btn.addEventListener("click", function () {
                const pk = this.getAttribute("data-yr-preset") || "all";
                yearOnlyUndated = false;
                if (pk === "all") {
                    yearMin = 0;
                    yearMax = 0;
                } else if (pk === "undated") {
                    yearMin = 0;
                    yearMax = 0;
                    yearOnlyUndated = true;
                } else if (pk === "classic") {
                    yearMin = 0;
                    yearMax = classicMaxYear;
                } else if (pk === "0y") {
                    yearMin = currentYear;
                    yearMax = currentYear;
                } else {
                    const rm = pk.match(/^(\d+)y$/);
                    if (rm) {
                        yearMin = currentYear - parseInt(rm[1], 10);
                        yearMax = currentYear;
                    }
                }
                syncYearsUi();
                updateFilters();
                closeYearsPopover();
            });
        });

        yearExactBtns.forEach(btn => {
            btn.addEventListener("click", function () {
                const yr = parseInt(this.getAttribute("data-yr-exact") || "0", 10);
                if (!yr) return;
                yearOnlyUndated = false;
                yearMin = yr;
                yearMax = yr;
                syncYearsUi();
                updateFilters();
                closeYearsPopover();
            });
        });

        yearModeBtns.forEach(btn => {
            btn.addEventListener("click", function () {
                const m = this.getAttribute("data-yr-mode") || "eff";
                yearMode = (m === "pub" || m === "push") ? m : "eff";
                syncYearsUi();
                updateFilters();
            });
        });

        if (yearIncUndatedBtn) {
            yearIncUndatedBtn.addEventListener("click", function () {
                yearIncludeUndated = !yearIncludeUndated;
                syncYearsUi();
                updateFilters();
            });
        }

        if (yearClearBtn) {
            yearClearBtn.addEventListener("click", function () {
                resetYearState();
                updateFilters();
            });
        }

        const handleYearInput = (isMin, el) => {
            const raw = String(el.value || "").trim();
            if (!raw) {
                if (isMin) yearMin = 0;
                else yearMax = 0;
                yearOnlyUndated = false;
                syncYearsUi();
                updateFilters();
                return;
            }
            const parsed = parseInt(raw, 10);
            if (raw.length === 4 && Number.isFinite(parsed) && parsed >= 1990 && parsed <= 2100) {
                if (isMin) yearMin = parsed;
                else yearMax = parsed;
                yearOnlyUndated = false;
                syncYearsUi();
                updateFilters();
            }
        };
        if (yearMinInput) yearMinInput.addEventListener("input", function () { handleYearInput(true, this); });
        if (yearMaxInput) yearMaxInput.addEventListener("input", function () { handleYearInput(false, this); });

        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                activeFilters.clear();
                resetYearState();
                activeChapter = "all";
                if (subtopicSelect) subtopicSelect.value = "all";
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                activeSort = "default";
                videoView = "list";
                allExpanded = false;
                flatView = false;
                clearFlatView();
                clearVideoCardsView();
                if (isVideoPage) {
                    targets.forEach(item => {
                        if (item.type === "details") item.element.open = false;
                    });
                }
                syncSortButtons();
                syncVideoViewButtons();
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
                    resetYearState();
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

        // Allow .v2-cat-intel stat chips and jump link to filter/scroll and optionally focus search.
        filterContainer.__applyIntelAction = function (filterKey, shouldFocusSearch) {
            if (filterKey === "all") {
                activeFilters.clear();
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                syncPillStates();
                updateFilters();
            } else if (filterKey) {
                const normalizedKey = urlKeyAliases.get(filterKey) || filterKey;
                const matchingPill = pills.find(p => p.getAttribute("data-filter") === normalizedKey);
                activeFilters.clear();
                searchInput.value = "";
                searchText = "";
                searchClear.hidden = true;
                if (matchingPill && normalizedKey !== "all") {
                    activeFilters.add(normalizedKey);
                    if (matchingPill.getAttribute("data-tier") === "secondary") {
                        syncMoreDrawer(true);
                    }
                }
                syncPillStates();
                updateFilters();
            }
            if (typeof filterContainer.scrollIntoView === "function") {
                filterContainer.scrollIntoView({ behavior: "smooth", block: "start" });
            }
            if (shouldFocusSearch && searchInput) {
                try {
                    searchInput.focus({ preventScroll: true });
                } catch (_) {
                    searchInput.focus();
                }
            }
        };
    }

    // Route Category Intelligence Bar chips (Curated / Fresh / CNCF / Filter Links) cleanly
    // through initFilterWidget so clicking "Filter N Links ↓" focuses search immediately.
    function bindCatIntelActionsOnce() {
        if (window.__v2CatIntelBound) return;
        window.__v2CatIntelBound = true;

        document.addEventListener("click", function (e) {
            if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
            const target = e.target && e.target.closest ? e.target : null;
            if (!target) return;
            const actionLink = target.closest("a[data-intel-filter], a.v2-intel-chip--jump");
            if (!actionLink || !actionLink.closest(".v2-cat-intel")) return;
            const filterContainer = document.querySelector(".v2-filter-container");
            if (!filterContainer || typeof filterContainer.__applyIntelAction !== "function") return;
            e.preventDefault();
            const isJump = actionLink.classList.contains("v2-intel-chip--jump");
            const filterKey = isJump ? null : actionLink.getAttribute("data-intel-filter");
            filterContainer.__applyIntelAction(filterKey, isJump);
            try {
                const url = new URL(window.location.href);
                url.hash = "curated-resources";
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore sandboxed history restrictions.
            }
        });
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

            const directKey = (tagSpan.getAttribute("data-vtag") || "").trim().toUpperCase();
            let tagText = directKey || tagSpan.textContent.trim().replace(/[\[\]]/g, "").toUpperCase();
            if (!directKey && tagText.includes("CONTENT")) tagText = tagText.replace(" CONTENT", "");
            filterContainer.__resetAndFilter(tagText, tagSpan.textContent.trim());
        });
    }

    // One-click shareable anchor copy inside Learning Dimension video cards.
    function bindVideoCopyOnce() {
        if (window.__v2VideoCopyBound) return;
        window.__v2VideoCopyBound = true;
        document.addEventListener("click", function (e) {
            const target = e.target && e.target.closest ? e.target : null;
            if (!target) return;
            const btn = target.closest(".v2-video-copy-btn");
            if (!btn) return;
            const anchor = btn.getAttribute("data-copy-anchor") || "";
            if (!anchor) return;
            const fullUrl = `${window.location.origin}${window.location.pathname}${anchor}`;
            if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(fullUrl).then(() => {
                    btn.textContent = "✓ Copied";
                    setTimeout(() => { btn.textContent = "🔗 Copy Link"; }, 1600);
                }).catch(() => {});
            } else {
                btn.textContent = "✓ Copied";
                setTimeout(() => { btn.textContent = "🔗 Copy Link"; }, 1600);
            }
        });
    }

    // Inject inline ▶ Watch / ▶ Short / 🎙️ Play buttons into ranked Top-15 drawers on / and /videos/.
    function initRankedDrawerWatchButtons() {
        document.querySelectorAll(".video-ranked-drawers details").forEach(details => {
            const drawerKey = details.getAttribute("data-video-drawer") || "";
            const isShort = drawerKey.endsWith("-shorts");
            const isPod = drawerKey === "nubenetes-podcasts";
            details.querySelectorAll("li").forEach(li => {
                if (li.querySelector(".v2-drawer-watch")) return;
                const anchors = Array.from(li.querySelectorAll("a[href]"));
                const ytLink = anchors.find(a => {
                    const h = a.getAttribute("href") || "";
                    return h.includes("youtube.com/watch") || h.includes("youtube.com/shorts");
                });
                if (!ytLink) return;
                const ytHref = ytLink.getAttribute("href") || "";
                const m = ytHref.match(/(?:[?&]v=|\/shorts\/)([A-Za-z0-9_-]{11})/);
                if (!m) return;
                const vid = m[1];
                const titleLink = anchors[0];
                const titleTxt = titleLink ? (titleLink.textContent || "YouTube Video").trim() : "YouTube Video";
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "v2-inline-watch v2-drawer-watch";
                btn.setAttribute("data-yt-embed", `https://www.youtube-nocookie.com/embed/${vid}`);
                btn.setAttribute("data-yt-raw", ytHref);
                btn.setAttribute("data-yt-short", isShort ? "1" : "0");
                btn.setAttribute("data-yt-title", titleTxt);
                btn.textContent = isShort ? "▶ Short" : (isPod ? "🎙️ Play" : "▶ Watch");
                ytLink.parentNode.insertBefore(btn, ytLink);
                ytLink.parentNode.insertBefore(document.createTextNode(" "), ytLink);
            });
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

    function resolveAdvisorScriptSrc() {
        const filterScript = document.querySelector('script[src*="v2_filter.js"]');
        const baseSrc = filterScript ? filterScript.getAttribute("src") : "/static/v2_filter.js";
        return baseSrc.replace("v2_filter.js", "v2_advisor.js");
    }

    function prefetchAdvisorScript() {
        if (window.__nbAdvisorPrefetched || window.__nbAdvisorLoaded || window.__nbAdvisorLoading) return;
        window.__nbAdvisorPrefetched = true;
        try {
            const link = document.createElement("link");
            link.rel = "prefetch";
            link.as = "script";
            link.href = resolveAdvisorScriptSrc();
            document.head.appendChild(link);
        } catch (_) {}
    }

    function openAdvisorWithLazyLoad(opts) {
        const options = opts || {};
        if (window.NubenetesAdvisor && typeof window.NubenetesAdvisor.open === "function") {
            window.NubenetesAdvisor.open(options);
            return;
        }
        window.__nbAdvisorPendingOpen = options;
        if (window.__nbAdvisorLoading) return;
        window.__nbAdvisorLoading = true;
        const script = document.createElement("script");
        script.src = resolveAdvisorScriptSrc();
        script.async = true;
        script.onload = function () {
            window.__nbAdvisorLoaded = true;
            window.__nbAdvisorLoading = false;
            if (window.__nbAdvisorPendingOpen && window.NubenetesAdvisor && typeof window.NubenetesAdvisor.open === "function") {
                const pending = window.__nbAdvisorPendingOpen;
                window.__nbAdvisorPendingOpen = null;
                window.NubenetesAdvisor.open(pending);
            }
        };
        script.onerror = function () {
            window.__nbAdvisorLoading = false;
        };
        document.head.appendChild(script);
    }

    function initAdvisorTriggers() {
        const pathname = (window.location && window.location.pathname) ? String(window.location.pathname) : "/";
        if (pathname.startsWith("/v1/")) return;

        // Mount Ask AI trigger in the sticky top header (.md-header__inner) to keep .nb-quicknav strictly 1-row.
        if (!document.getElementById("nb-advisor-open")) {
            const headerInner = document.querySelector(".md-header__inner");
            if (headerInner) {
                const headerBtn = document.createElement("button");
                headerBtn.type = "button";
                headerBtn.id = "nb-advisor-open";
                headerBtn.className = "nb-header-advisor-btn";
                headerBtn.setAttribute("aria-label", "Open Nubenetes AI Architect Advisor (Ctrl+J or Cmd+J)");
                headerBtn.setAttribute("title", "Ask Nubenetes AI Architect in any language — compare tools, licenses, CNCF maturity & SVG blueprints (Cmd/Ctrl+J)");
                headerBtn.setAttribute("aria-haspopup", "dialog");
                headerBtn.setAttribute("aria-controls", "nb-advisor-dialog");

                const iconSpan = document.createElement("span");
                iconSpan.setAttribute("aria-hidden", "true");
                iconSpan.textContent = "\u2728";
                const labelSpan = document.createElement("span");
                labelSpan.className = "nb-header-advisor-btn__label";
                labelSpan.textContent = "Ask AI";
                const kbdSpan = document.createElement("kbd");
                kbdSpan.className = "nb-header-advisor-btn__kbd";
                kbdSpan.setAttribute("aria-hidden", "true");
                kbdSpan.textContent = "\u2318J";

                headerBtn.appendChild(iconSpan);
                headerBtn.appendChild(labelSpan);
                headerBtn.appendChild(kbdSpan);

                const searchBox = headerInner.querySelector ? headerInner.querySelector(".md-search") : null;
                if (searchBox && searchBox.parentNode === headerInner && typeof headerInner.insertBefore === "function") {
                    headerInner.insertBefore(headerBtn, searchBox);
                } else {
                    headerInner.appendChild(headerBtn);
                }
            }
        }

        // Mount contextual Ask AI Advisor chip on every V2 Category Hub Intelligence Bar (.v2-cat-intel__stats).
        const statsBar = document.querySelector(".v2-cat-intel__stats");
        if (statsBar && !statsBar.querySelector("[data-nb-hub-advisor]")) {
            const hubAdvBtn = document.createElement("button");
            hubAdvBtn.type = "button";
            hubAdvBtn.className = "v2-intel-chip v2-intel-chip--advisor";
            hubAdvBtn.setAttribute("data-nb-hub-advisor", "1");
            hubAdvBtn.setAttribute("aria-haspopup", "dialog");
            hubAdvBtn.setAttribute("aria-controls", "nb-advisor-dialog");
            hubAdvBtn.setAttribute("title", "Ask Nubenetes AI Architect about this hub in any language");
            hubAdvBtn.textContent = "\u2728 Ask AI Advisor";
            const v1Chip = statsBar.querySelector(".v2-intel-v1");
            if (v1Chip && v1Chip.parentNode === statsBar && typeof statsBar.insertBefore === "function") {
                statsBar.insertBefore(hubAdvBtn, v1Chip);
            } else {
                statsBar.appendChild(hubAdvBtn);
            }
        }

        const openBtns = Array.from(document.querySelectorAll("#nb-advisor-open, #nb-hero-advisor-trigger, #nb-guide-advisor-btn, [data-nb-hub-advisor]"));
        openBtns.forEach(function (btn) {
            if (btn.dataset.nbAdvisorBound === "1") return;
            btn.dataset.nbAdvisorBound = "1";
            btn.addEventListener("pointerenter", prefetchAdvisorScript, { once: true });
            btn.addEventListener("focusin", prefetchAdvisorScript, { once: true });
            btn.addEventListener("click", function () {
                if (btn.id === "nb-guide-advisor-btn") {
                    const guidePop = document.getElementById("nb-pop-guide");
                    if (guidePop && typeof guidePop.hidePopover === "function") {
                        try { guidePop.hidePopover(); } catch (_) {}
                    }
                }
                openAdvisorWithLazyLoad({});
            });
        });

        const chips = Array.from(document.querySelectorAll("[data-advisor-q]"));
        chips.forEach(function (chip) {
            if (chip.dataset.nbAdvisorBound === "1") return;
            chip.dataset.nbAdvisorBound = "1";
            chip.addEventListener("pointerenter", prefetchAdvisorScript, { once: true });
            chip.addEventListener("focusin", prefetchAdvisorScript, { once: true });
            chip.addEventListener("click", function () {
                const q = chip.getAttribute("data-advisor-q") || "";
                openAdvisorWithLazyLoad({ query: q, autoSubmit: Boolean(q) });
            });
        });

        if (window.NubenetesAdvisor && typeof window.NubenetesAdvisor.syncPageContext === "function") {
            window.NubenetesAdvisor.syncPageContext();
        }

        try {
            const href = (window.location && window.location.href) ? String(window.location.href) : "";
            const search = (window.location && window.location.search) ? String(window.location.search) : "";
            if (search && search.indexOf("ask=") !== -1 && window.__nbAdvisorLastAskHref !== href) {
                const params = new URLSearchParams(search);
                const askQ = (params.get("ask") || "").trim();
                if (askQ) {
                    window.__nbAdvisorLastAskHref = href;
                    openAdvisorWithLazyLoad({ query: askQ, autoSubmit: true });
                }
            }
        } catch (_) {}
    }

    // Press Cmd/Ctrl+K anywhere to toggle global search, Cmd/Ctrl+J (or Cmd/Ctrl+Shift+K)
    // to open the AI Architect Advisor, or "/" outside form inputs to jump to local filter.
    function bindSlashShortcutOnce() {
        if (window.__v2SlashShortcutBound) return;
        window.__v2SlashShortcutBound = true;
        document.addEventListener("keydown", function (e) {
            const keyLower = String(e.key || "").toLowerCase();
            if ((e.metaKey || e.ctrlKey) && !e.altKey && e.shiftKey && keyLower === "j") {
                const pathname = (window.location && window.location.pathname) ? String(window.location.pathname) : "/";
                if (!pathname.startsWith("/v1/")) {
                    e.preventDefault();
                    const dlg = document.getElementById("nb-advisor-dialog");
                    if (dlg && dlg.open && window.NubenetesAdvisor && typeof window.NubenetesAdvisor.toggleExpanded === "function") {
                        window.NubenetesAdvisor.toggleExpanded();
                    } else {
                        openAdvisorWithLazyLoad({ expand: true });
                    }
                    return;
                }
            }
            if ((e.metaKey || e.ctrlKey) && !e.altKey && (
                (!e.shiftKey && keyLower === "j") || (e.shiftKey && keyLower === "k")
            )) {
                const pathname = (window.location && window.location.pathname) ? String(window.location.pathname) : "/";
                if (!pathname.startsWith("/v1/")) {
                    e.preventDefault();
                    const dlg = document.getElementById("nb-advisor-dialog");
                    if (dlg && dlg.open && typeof dlg.close === "function") {
                        dlg.close();
                    } else {
                        openAdvisorWithLazyLoad({});
                    }
                    return;
                }
            }
            if ((e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey && keyLower === "k") {
                e.preventDefault();
                const searchModalToggle = document.getElementById("__search");
                if (searchModalToggle && searchModalToggle.checked) {
                    searchModalToggle.checked = false;
                    try {
                        if (typeof Event === "function" && typeof searchModalToggle.dispatchEvent === "function") {
                            searchModalToggle.dispatchEvent(new Event("change", { bubbles: true }));
                        }
                    } catch (_) {}
                } else {
                    openGlobalPortalSearch("");
                }
                return;
            }
            if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
            const active = document.activeElement;
            if (active && (["INPUT", "TEXTAREA", "SELECT"].includes(active.tagName) || active.isContentEditable)) return;
            const searchModalToggle = document.getElementById("__search");
            if (searchModalToggle && searchModalToggle.checked) return;
            const targetInput = findActiveLocalSearchInput();
            if (!targetInput) {
                e.preventDefault();
                openGlobalPortalSearch("");
                return;
            }
            e.preventDefault();
            targetInput.focus();
            targetInput.select();
        });
    }

    // Filterable Visual Architecture Blueprints Gallery (/blueprints/).
    function initBlueprintGallery() {
        const gallery = document.querySelector(".nb-bp-gallery");
        if (!gallery) {
            if (window.__nbBpTocObserver) {
                try { window.__nbBpTocObserver.disconnect(); } catch (_) {}
                window.__nbBpTocObserver = null;
            }
            const staleSidebar = document.querySelector(".md-sidebar--secondary");
            if (staleSidebar) staleSidebar.classList.remove("nb-bp-sidebar-active");
            const staleToc = document.getElementById("nb-bp-toc");
            if (staleToc) staleToc.remove();
            return;
        }
        if (gallery.dataset.bound === "1") return;
        gallery.dataset.bound = "1";

        const searchInput = gallery.querySelector("#nb-bp-search");
        const clearBtn = gallery.querySelector("#nb-bp-search-clear");
        const shortcutHint = gallery.querySelector(".v2-shortcut-hint");
        const trackSelect = gallery.querySelector("#nb-bp-track");
        const catSelect = gallery.querySelector("#nb-bp-category");
        const sortSelect = gallery.querySelector("#nb-bp-sort");
        const viewBtns = Array.from(gallery.querySelectorAll(".nb-bp-view-btn"));
        const pillToolbar = gallery.querySelector(".nb-bp-pill-toolbar");
        const pills = Array.from(gallery.querySelectorAll(".nb-bp-pill"));
        const resetBtn = gallery.querySelector("#nb-bp-reset");
        const shareCtrl = mountShareViewControl(resetBtn);
        const emptyEl = gallery.querySelector("#nb-bp-empty");
        const emptyResetBtn = gallery.querySelector("#nb-bp-empty-reset");
        const visibleEl = gallery.querySelector("#nb-bp-visible");
        const cards = Array.from(gallery.querySelectorAll(".nb-bp-card"));
        const trackSections = Array.from(gallery.querySelectorAll(".nb-bp-track-section"));

        const setElHidden = (el, isHidden) => {
            if (!el) return;
            el.hidden = Boolean(isHidden);
            if (isHidden) el.setAttribute("hidden", "");
            else el.removeAttribute("hidden");
        };

        // Hydrate the pre-rendered 2-level Track -> Category Hubs tree into Material's right sidebar
        const tocRoot = gallery.querySelector("#nb-bp-toc") || document.getElementById("nb-bp-toc");
        const secSidebar = document.querySelector(".md-sidebar--secondary");
        const secNav = secSidebar ? (secSidebar.querySelector(".md-nav--secondary") || secSidebar) : null;
        if (tocRoot && secNav) {
            const existingToc = secNav.querySelector("#nb-bp-toc");
            if (existingToc && existingToc !== tocRoot) existingToc.remove();
            secNav.appendChild(tocRoot);
            setElHidden(tocRoot, false);
            secSidebar.classList.add("nb-bp-sidebar-active");
        }

        const tocTotalEl = tocRoot ? tocRoot.querySelector("#nb-bp-toc-total") : null;
        const tocResetBtn = tocRoot ? tocRoot.querySelector("#nb-bp-toc-reset") : null;
        const tocExpandBtn = tocRoot ? tocRoot.querySelector("#nb-bp-toc-expand") : null;
        const tocGroups = tocRoot ? Array.from(tocRoot.querySelectorAll(".nb-bp-toc__group")) : [];
        const tocTrackLinks = tocRoot ? Array.from(tocRoot.querySelectorAll("[data-bp-toc-track]")) : [];
        const tocCatBtns = tocRoot ? Array.from(tocRoot.querySelectorAll("[data-bp-toc-cat]")) : [];
        const tocGlobalCatBtns = tocRoot ? Array.from(tocRoot.querySelectorAll("[data-bp-toc-global-cat]")) : [];

        const tocGroupMap = new Map();
        tocGroups.forEach(grp => {
            const t = grp.getAttribute("data-toc-track-group") || "";
            if (t) tocGroupMap.set(t, grp);
        });
        const tocTrackCountMap = new Map();
        if (tocRoot) {
            tocRoot.querySelectorAll("[data-toc-track-count]").forEach(el => {
                tocTrackCountMap.set(el.getAttribute("data-toc-track-count") || "", el);
            });
        }
        const tocCatCountMap = new Map();
        if (tocRoot) {
            tocRoot.querySelectorAll("[data-toc-cat-count]").forEach(el => {
                tocCatCountMap.set(el.getAttribute("data-toc-cat-count") || "", el);
            });
        }
        const tocGlobalCatCountMap = new Map();
        if (tocRoot) {
            tocRoot.querySelectorAll("[data-toc-global-cat-count]").forEach(el => {
                tocGlobalCatCountMap.set(el.getAttribute("data-toc-global-cat-count") || "", el);
            });
        }

        const syncExpandAllLabel = () => {
            if (!tocExpandBtn || !tocGroups.length) return;
            const allOpen = tocGroups.every(g => g.classList.contains("is-open"));
            tocExpandBtn.textContent = allOpen ? "Collapse all" : "Expand all";
            tocExpandBtn.setAttribute("aria-expanded", String(allOpen));
        };

        const setTocGroupOpen = (tnumStr, open) => {
            const grp = tocGroupMap.get(String(tnumStr));
            if (!grp) return;
            grp.classList.toggle("is-open", Boolean(open));
            const toggleBtn = grp.querySelector("[data-bp-toc-toggle]");
            if (toggleBtn) toggleBtn.setAttribute("aria-expanded", String(Boolean(open)));
            const listEl = grp.querySelector("[data-toc-cats]");
            setElHidden(listEl, !open);
            syncExpandAllLabel();
        };

        const setActiveScrollTrack = (tnumStr) => {
            const key = String(tnumStr || "");
            let activeLinkEl = null;
            tocTrackLinks.forEach(link => {
                const isCurr = (link.getAttribute("data-bp-toc-track") || "") === key;
                link.classList.toggle("is-current", isCurr);
                if (isCurr) {
                    link.setAttribute("aria-current", "true");
                    activeLinkEl = link;
                } else {
                    link.removeAttribute("aria-current");
                }
            });
            if (activeLinkEl) keepSidebarLinkVisible(activeLinkEl);
        };

        // In-sidebar "Jump to track or hub..." mini-filter on /blueprints/
        if (tocRoot && !tocRoot.querySelector("#nb-bp-toc-filter-input") && (tocGroups.length + tocCatBtns.length >= 6)) {
            const bpFilterWrap = document.createElement("div");
            bpFilterWrap.className = "nb-bp-toc__filter";
            const bpFilterInput = document.createElement("input");
            bpFilterInput.type = "search";
            bpFilterInput.id = "nb-bp-toc-filter-input";
            bpFilterInput.className = "nb-bp-toc__filter-input";
            bpFilterInput.setAttribute("placeholder", "Jump to track or hub…");
            bpFilterInput.setAttribute("aria-label", "Jump to track or hub");
            bpFilterInput.setAttribute("autocomplete", "off");
            const bpFilterClear = document.createElement("button");
            bpFilterClear.type = "button";
            bpFilterClear.className = "nb-bp-toc__filter-clear";
            bpFilterClear.setAttribute("aria-label", "Clear track filter");
            bpFilterClear.textContent = "×";
            bpFilterClear.hidden = true;
            bpFilterWrap.appendChild(bpFilterInput);
            bpFilterWrap.appendChild(bpFilterClear);

            const bpHdr = tocRoot.querySelector(".nb-bp-toc__header");
            if (bpHdr && bpHdr.parentNode === tocRoot) {
                if (bpHdr.nextSibling) tocRoot.insertBefore(bpFilterWrap, bpHdr.nextSibling);
                else tocRoot.appendChild(bpFilterWrap);
            } else {
                const tracksEl = tocRoot.querySelector(".nb-bp-toc__tracks");
                if (tracksEl && tracksEl.parentNode === tocRoot) tocRoot.insertBefore(bpFilterWrap, tracksEl);
                else tocRoot.insertBefore(bpFilterWrap, tocRoot.firstChild);
            }

            const applyBpTocJumpFilter = () => {
                const jq = (bpFilterInput.value || "").trim().toLowerCase();
                bpFilterClear.hidden = !jq;
                tocGroups.forEach(grp => {
                    const tnum = grp.getAttribute("data-toc-track-group") || "";
                    const tLink = grp.querySelector("[data-bp-toc-track]");
                    const grpText = (tLink ? (tLink.textContent || "") : "").toLowerCase();
                    const catBtnsInGrp = Array.from(grp.querySelectorAll("[data-bp-toc-cat]"));
                    if (!jq) {
                        grp.classList.remove("is-toc-search-hidden");
                        catBtnsInGrp.forEach(btn => {
                            if (btn.parentElement) btn.parentElement.classList.remove("is-toc-search-hidden");
                        });
                        return;
                    }
                    const grpMatches = matchesSearchTokens(grpText, jq);
                    let anyChildMatches = false;
                    catBtnsInGrp.forEach(btn => {
                        const cText = ((btn.textContent || "") + " " + (btn.getAttribute("data-bp-toc-cat") || "").replace(/-/g, " ")).toLowerCase();
                        const match = grpMatches || matchesSearchTokens(cText, jq);
                        if (match) anyChildMatches = true;
                        if (btn.parentElement) btn.parentElement.classList.toggle("is-toc-search-hidden", !match);
                    });
                    const showGrp = grpMatches || anyChildMatches;
                    grp.classList.toggle("is-toc-search-hidden", !showGrp);
                    if (anyChildMatches && !grpMatches && tnum) setTocGroupOpen(tnum, true);
                });
            };

            bpFilterInput.addEventListener("input", applyBpTocJumpFilter);
            bpFilterInput.addEventListener("keydown", (ev) => {
                if (ev.key === "Escape" && bpFilterInput.value) {
                    ev.preventDefault();
                    bpFilterInput.value = "";
                    applyBpTocJumpFilter();
                } else if (ev.key === "Enter") {
                    ev.preventDefault();
                    const firstLink = tocTrackLinks.find(l => {
                        const grp = l.closest ? l.closest(".nb-bp-toc__group") : null;
                        return !grp || !grp.classList.contains("is-toc-search-hidden");
                    });
                    if (firstLink) firstLink.click();
                }
            });
            bpFilterClear.addEventListener("click", () => {
                bpFilterInput.value = "";
                applyBpTocJumpFilter();
                bpFilterInput.focus();
            });
        }

        const syncBpSidebar = (q, track, cat, groupMap, visibleCount, hasActiveFilter) => {
            if (!tocRoot) return;
            if (tocTotalEl) tocTotalEl.textContent = String(visibleCount);
            setElHidden(tocResetBtn, !hasActiveFilter);

            const trackCounts = new Map();
            const trackCatCounts = new Map();
            const globalCatCounts = new Map();

            cards.forEach(card => {
                const haystack = (card.dataset.search || "").toLowerCase();
                const cardTrack = card.dataset.track || "";
                const cardCat = card.dataset.cat || "";
                const cardTags = (card.dataset.tags || "").split("|");
                if (!matchesSearchTokens(haystack, q)) return;
                if (activeTags.size > 0 && !matchesBpGroups(cardTags, groupMap, null)) return;

                const tcKey = `${cardTrack}:${cardCat}`;
                trackCatCounts.set(tcKey, (trackCatCounts.get(tcKey) || 0) + 1);
                globalCatCounts.set(cardCat, (globalCatCounts.get(cardCat) || 0) + 1);
                if (cat === "all" || cardCat === cat) {
                    trackCounts.set(cardTrack, (trackCounts.get(cardTrack) || 0) + 1);
                }
            });

            tocTrackCountMap.forEach((el, tKey) => {
                el.textContent = String(trackCounts.get(tKey) || 0);
            });
            tocCatCountMap.forEach((el, tcKey) => {
                el.textContent = String(trackCatCounts.get(tcKey) || 0);
            });
            tocGlobalCatCountMap.forEach((el, cKey) => {
                el.textContent = String(globalCatCounts.get(cKey) || 0);
            });

            tocTrackLinks.forEach(link => {
                const linkTrack = link.getAttribute("data-bp-toc-track") || "";
                const isFiltAct = track !== "all" && linkTrack === track;
                const cnt = trackCounts.get(linkTrack) || 0;
                link.classList.toggle("is-filter-active", isFiltAct);
                link.classList.toggle("is-zero", cnt === 0 && !isFiltAct);
                if (isFiltAct) setTocGroupOpen(linkTrack, true);
            });

            tocCatBtns.forEach(btn => {
                const btnCat = btn.getAttribute("data-bp-toc-cat") || "";
                const btnTrack = btn.getAttribute("data-bp-toc-cat-track") || "";
                const isAct = cat !== "all" && btnCat === cat && (track === "all" || track === btnTrack);
                const cnt = trackCatCounts.get(`${btnTrack}:${btnCat}`) || 0;
                btn.classList.toggle("is-active", isAct);
                btn.setAttribute("aria-pressed", String(isAct));
                btn.classList.toggle("is-zero", cnt === 0 && !isAct);
                if (isAct) setTocGroupOpen(btnTrack, true);
            });

            tocGlobalCatBtns.forEach(btn => {
                const btnCat = btn.getAttribute("data-bp-toc-global-cat") || "";
                const isAct = cat !== "all" && btnCat === cat && track === "all";
                const cnt = globalCatCounts.get(btnCat) || 0;
                btn.classList.toggle("is-active", isAct);
                btn.setAttribute("aria-pressed", String(isAct));
                btn.classList.toggle("is-zero", cnt === 0 && !isAct);
            });
            syncMobileTocCount();
        };

        if (pillToolbar) setupToolbarRovingTabindex(pillToolbar);

        let currentView = "grid";
        const activeTags = new Set();
        const tagGroupMap = new Map();
        pills.forEach(p => {
            const key = p.getAttribute("data-bp-filter") || "";
            if (key && key !== "all") {
                tagGroupMap.set(key, p.getAttribute("data-bp-group") || "tag");
            }
        });

        const buildBpGroupMap = () => {
            const groups = new Map();
            activeTags.forEach(key => {
                const grp = tagGroupMap.get(key) || "tag";
                if (!groups.has(grp)) groups.set(grp, []);
                groups.get(grp).push(key);
            });
            return groups;
        };

        const matchesBpGroups = (cardTags, groupMap, ignoreGroup) => {
            for (const [grp, keys] of groupMap.entries()) {
                if (ignoreGroup && grp === ignoreGroup) continue;
                if (!keys.some(k => cardTags.includes(k))) return false;
            }
            return true;
        };

        const updateBpPillCounts = (q, track, cat, groupMap) => {
            const allPill = pills.find(p => (p.getAttribute("data-bp-filter") || "") === "all");
            if (allPill) {
                const cntEl = allPill.querySelector(".v2-pill-count");
                if (cntEl) {
                    let baseCount = 0;
                    cards.forEach(card => {
                        const haystack = (card.dataset.search || "").toLowerCase();
                        const cardTrack = card.dataset.track || "";
                        const cardCat = card.dataset.cat || "";
                        if (matchesSearchTokens(haystack, q) && (track === "all" || cardTrack === track) && (cat === "all" || cardCat === cat)) {
                            baseCount++;
                        }
                    });
                    cntEl.textContent = String(baseCount);
                }
            }
            pills.forEach(p => {
                const key = p.getAttribute("data-bp-filter") || "";
                if (!key || key === "all") return;
                const grp = tagGroupMap.get(key) || "tag";
                let cnt = 0;
                cards.forEach(card => {
                    const haystack = (card.dataset.search || "").toLowerCase();
                    const cardTrack = card.dataset.track || "";
                    const cardCat = card.dataset.cat || "";
                    const cardTags = (card.dataset.tags || "").split("|");
                    if (!matchesSearchTokens(haystack, q)) return;
                    if (track !== "all" && cardTrack !== track) return;
                    if (cat !== "all" && cardCat !== cat) return;
                    if (!matchesBpGroups(cardTags, groupMap, grp)) return;
                    if (cardTags.includes(key)) cnt++;
                });
                const cntEl = p.querySelector(".v2-pill-count");
                if (cntEl) cntEl.textContent = String(cnt);
                p.classList.toggle("v2-pill--zero", cnt === 0 && !activeTags.has(key));
            });
        };

        const syncView = () => {
            gallery.classList.toggle("nb-bp-gallery--compact", currentView === "compact");
            viewBtns.forEach(b => {
                const active = (b.getAttribute("data-bp-view") || "grid") === currentView;
                b.setAttribute("aria-pressed", String(active));
            });
        };

        const applyGalleryFilters = (pushUrl = true) => {
            const rawQ = searchInput ? searchInput.value : "";
            const q = rawQ.trim().toLowerCase();
            const track = (trackSelect && trackSelect.value) ? trackSelect.value : "all";
            const cat = (catSelect && catSelect.value) ? catSelect.value : "all";
            const groupMap = buildBpGroupMap();
            let visibleCount = 0;

            if (clearBtn) clearBtn.hidden = !rawQ;
            if (shortcutHint) shortcutHint.hidden = Boolean(rawQ);

            cards.forEach(card => {
                const haystack = (card.dataset.search || "").toLowerCase();
                const cardTrack = card.dataset.track || "";
                const cardCat = card.dataset.cat || "";
                const cardTags = (card.dataset.tags || "").split("|");

                const okQ = matchesSearchTokens(haystack, q);
                const okTrack = track === "all" || cardTrack === track;
                const okCat = cat === "all" || cardCat === cat;
                const okTag = activeTags.size === 0 || matchesBpGroups(cardTags, groupMap, null);
                const match = okQ && okTrack && okCat && okTag;

                card.classList.toggle("nb-bp-hidden", !match);
                if (match) visibleCount++;
            });

            const bpSort = sortSelect ? (sortSelect.value || "track") : "track";
            trackSections.forEach(sec => {
                const grid = sec.querySelector(".nb-bp-grid");
                const secCards = Array.from(sec.querySelectorAll(".nb-bp-card"));
                if (grid && secCards.length > 1) {
                    const sortedCards = secCards.slice().sort((a, b) => {
                        if (bpSort === "newest") {
                            return (parseInt(b.getAttribute("data-bp-order") || "0", 10) || 0)
                                - (parseInt(a.getAttribute("data-bp-order") || "0", 10) || 0);
                        }
                        if (bpSort === "az") {
                            return String(a.getAttribute("data-bp-title") || "").localeCompare(String(b.getAttribute("data-bp-title") || ""));
                        }
                        return (parseInt(a.getAttribute("data-bp-order") || "0", 10) || 0)
                            - (parseInt(b.getAttribute("data-bp-order") || "0", 10) || 0);
                    });
                    reorderDomNodes(grid, sortedCards);
                }
                const visInSec = secCards.filter(c => !c.classList.contains("nb-bp-hidden")).length;
                sec.classList.toggle("nb-bp-hidden", visInSec === 0);
                const secCountEl = sec.querySelector(".nb-bp-track-count");
                if (secCountEl) secCountEl.textContent = String(visInSec);
            });

            updateBpPillCounts(q, track, cat, groupMap);

            if (visibleEl) visibleEl.textContent = String(visibleCount);
            const hasActiveFilter = Boolean(q || track !== "all" || cat !== "all" || activeTags.size > 0 || bpSort !== "track");
            if (resetBtn) resetBtn.hidden = !hasActiveFilter;
            shareCtrl.sync(hasActiveFilter);
            if (emptyEl) emptyEl.hidden = visibleCount > 0;
            syncSearchRescue(emptyEl, rawQ, visibleCount, "blueprints");
            syncBpSidebar(q, track, cat, groupMap, visibleCount, hasActiveFilter);

            if (pushUrl) {
                try {
                    const url = new URL(window.location.href);
                    q ? url.searchParams.set("q", q) : url.searchParams.delete("q");
                    track !== "all" ? url.searchParams.set("track", track) : url.searchParams.delete("track");
                    cat !== "all" ? url.searchParams.set("cat", cat) : url.searchParams.delete("cat");
                    bpSort !== "track" ? url.searchParams.set("sort", bpSort) : url.searchParams.delete("sort");
                    activeTags.size > 0 ? url.searchParams.set("tag", Array.from(activeTags).join(",")) : url.searchParams.delete("tag");
                    currentView === "compact" ? url.searchParams.set("view", "compact") : url.searchParams.delete("view");
                    window.history.replaceState(null, "", url.pathname + url.search + url.hash);
                } catch (_) {}
            }
        };

        const syncPills = () => {
            const isAll = activeTags.size === 0;
            pills.forEach(p => {
                const key = p.getAttribute("data-bp-filter") || "";
                const isAct = key === "all" ? isAll : activeTags.has(key);
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
        };

        const resetAllFilters = () => {
            if (searchInput) searchInput.value = "";
            if (trackSelect) trackSelect.value = "all";
            if (catSelect) catSelect.value = "all";
            if (sortSelect) sortSelect.value = "track";
            activeTags.clear();
            syncPills();
            applyGalleryFilters(true);
        };

        if (searchInput) {
            searchInput.addEventListener("input", () => applyGalleryFilters(true));
            searchInput.addEventListener("keydown", (e) => {
                if (e.key === "Escape" && searchInput.value) {
                    e.preventDefault();
                    searchInput.value = "";
                    applyGalleryFilters(true);
                }
            });
        }
        if (clearBtn) {
            clearBtn.addEventListener("click", () => {
                if (searchInput) {
                    searchInput.value = "";
                    searchInput.focus();
                }
                applyGalleryFilters(true);
            });
        }
        if (trackSelect) trackSelect.addEventListener("change", () => applyGalleryFilters(true));
        if (catSelect) catSelect.addEventListener("change", () => applyGalleryFilters(true));
        if (sortSelect) sortSelect.addEventListener("change", () => applyGalleryFilters(true));
        viewBtns.forEach(b => {
            b.addEventListener("click", () => {
                currentView = b.getAttribute("data-bp-view") || "grid";
                syncView();
                applyGalleryFilters(true);
            });
        });
        pills.forEach(p => {
            p.addEventListener("click", () => {
                const nextTag = p.getAttribute("data-bp-filter") || "all";
                if (nextTag === "all") {
                    activeTags.clear();
                } else if (activeTags.has(nextTag)) {
                    activeTags.delete(nextTag);
                } else {
                    activeTags.add(nextTag);
                }
                syncPills();
                applyGalleryFilters(true);
            });
        });
        gallery.addEventListener("click", (e) => {
            const catChip = e.target && e.target.closest ? e.target.closest("[data-bp-cat-jump]") : null;
            if (catChip && catSelect) {
                const slug = catChip.getAttribute("data-bp-cat-jump") || "all";
                catSelect.value = catSelect.value === slug ? "all" : slug;
                applyGalleryFilters(true);
                return;
            }
            const tagChip = e.target && e.target.closest ? e.target.closest("[data-bp-tag-jump]") : null;
            if (tagChip) {
                const tg = tagChip.getAttribute("data-bp-tag-jump") || "";
                if (tg && tagGroupMap.has(tg)) {
                    if (activeTags.has(tg)) activeTags.delete(tg);
                    else activeTags.add(tg);
                    syncPills();
                    applyGalleryFilters(true);
                }
            }
        });
        if (resetBtn) resetBtn.addEventListener("click", resetAllFilters);
        if (emptyResetBtn) emptyResetBtn.addEventListener("click", resetAllFilters);

        if (tocExpandBtn) {
            tocExpandBtn.addEventListener("click", () => {
                const allOpen = tocGroups.every(g => g.classList.contains("is-open"));
                tocGroups.forEach(grp => {
                    const t = grp.getAttribute("data-toc-track-group") || "";
                    if (t) setTocGroupOpen(t, !allOpen);
                });
            });
        }
        if (tocResetBtn) tocResetBtn.addEventListener("click", resetAllFilters);
        if (tocRoot) {
            tocRoot.addEventListener("click", (e) => {
                const tgt = e.target && e.target.closest ? e.target : null;
                if (!tgt) return;

                const toggleBtn = tgt.closest("[data-bp-toc-toggle]");
                if (toggleBtn) {
                    const tnum = toggleBtn.getAttribute("data-bp-toc-toggle") || "";
                    const grp = tocGroupMap.get(tnum);
                    if (grp) setTocGroupOpen(tnum, !grp.classList.contains("is-open"));
                    return;
                }

                const trackLink = tgt.closest("[data-bp-toc-track]");
                if (trackLink) {
                    e.preventDefault();
                    const tnum = trackLink.getAttribute("data-bp-toc-track") || "";
                    setTocGroupOpen(tnum, true);
                    if (trackSelect && trackSelect.value !== "all" && trackSelect.value !== tnum) {
                        trackSelect.value = "all";
                    }
                    if (catSelect && catSelect.value !== "all") {
                        const targetCat = catSelect.value;
                        const hasCatInTrack = cards.some(c => (c.dataset.track || "") === tnum && (c.dataset.cat || "") === targetCat);
                        if (!hasCatInTrack) catSelect.value = "all";
                    }
                    applyGalleryFilters(true);
                    setActiveScrollTrack(tnum);
                    const sec = document.getElementById(`track-${tnum}`);
                    if (sec) {
                        sec.scrollIntoView({ behavior: "smooth", block: "start" });
                        try { sec.focus({ preventScroll: true }); } catch (_) {
                            try { sec.focus(); } catch (__) {}
                        }
                    }
                    return;
                }

                const catBtn = tgt.closest("[data-bp-toc-cat]");
                if (catBtn) {
                    const cslug = catBtn.getAttribute("data-bp-toc-cat") || "all";
                    const tnum = catBtn.getAttribute("data-bp-toc-cat-track") || "all";
                    if (catSelect && trackSelect && catSelect.value === cslug && trackSelect.value === tnum) {
                        catSelect.value = "all";
                        trackSelect.value = "all";
                    } else {
                        if (trackSelect) trackSelect.value = tnum;
                        if (catSelect) catSelect.value = cslug;
                        setTocGroupOpen(tnum, true);
                        setActiveScrollTrack(tnum);
                    }
                    applyGalleryFilters(true);
                    const sec = document.getElementById(`track-${tnum}`);
                    if (sec) sec.scrollIntoView({ behavior: "smooth", block: "start" });
                    return;
                }

                const globalCatBtn = tgt.closest("[data-bp-toc-global-cat]");
                if (globalCatBtn) {
                    const cslug = globalCatBtn.getAttribute("data-bp-toc-global-cat") || "all";
                    if (catSelect && catSelect.value === cslug && (!trackSelect || trackSelect.value === "all")) {
                        catSelect.value = "all";
                    } else {
                        if (trackSelect) trackSelect.value = "all";
                        if (catSelect) catSelect.value = cslug;
                    }
                    applyGalleryFilters(true);
                    gallery.scrollIntoView({ behavior: "smooth", block: "start" });
                }
            });
        }

        const params = new URLSearchParams(window.location.search);
        if (params.get("q") && searchInput) searchInput.value = params.get("q");
        if (params.get("track") && trackSelect) trackSelect.value = params.get("track");
        if (params.get("cat") && catSelect) catSelect.value = params.get("cat");
        if (params.get("view") === "compact") currentView = "compact";
        if (params.get("tag")) {
            params.get("tag").split(",").forEach(t => {
                const clean = t.trim();
                if (clean && clean !== "all" && tagGroupMap.has(clean)) activeTags.add(clean);
            });
        }
        syncView();
        syncPills();
        if (params.get("q") || params.get("track") || params.get("cat") || activeTags.size > 0 || currentView === "compact") {
            applyGalleryFilters(false);
        } else {
            syncBpSidebar("", "all", "all", new Map(), cards.length, false);
        }
        setActiveScrollTrack(trackSelect && trackSelect.value !== "all" ? trackSelect.value : "1");

        // Scrollspy: native CSS scroll-target-group when supported, IntersectionObserver fallback otherwise
        if (window.__nbBpTocObserver) {
            try { window.__nbBpTocObserver.disconnect(); } catch (_) {}
            window.__nbBpTocObserver = null;
        }
        const supportsScrollTargetGroup =
            typeof CSS !== "undefined" &&
            typeof CSS.supports === "function" &&
            CSS.supports("scroll-target-group: auto");
        if (tocRoot && supportsScrollTargetGroup) {
            const syncNativeAria = () => {
                let currentTrack = "";
                tocTrackLinks.forEach(link => {
                    try {
                        if (link.matches(":target-current")) {
                            currentTrack = link.getAttribute("data-bp-toc-track") || "";
                        }
                    } catch (_) {}
                });
                if (currentTrack) setActiveScrollTrack(currentTrack);
            };
            document.addEventListener("scrollend", syncNativeAria);
        } else if (tocRoot && typeof IntersectionObserver !== "undefined" && trackSections.length) {
            window.__nbBpTocObserver = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const tnum = entry.target.getAttribute("data-track-section") || "";
                        if (tnum) setActiveScrollTrack(tnum);
                    }
                });
            }, { rootMargin: "-18% 0px -68% 0px", threshold: 0 });
            trackSections.forEach(sec => window.__nbBpTocObserver.observe(sec));
        }
    }

    // Native <dialog> full-viewport SVG Blueprint Viewer (pan, zoom, multi-SVG switcher,
    // prev/next stepping across filtered cards, deep-dive CTA, copy anchor).
    // Follows Modern Web Guidance for native modals: closedby="any" + Safari pointer fallback,
    // no role="dialog"/aria-modal, CSS scroll containment.
    function ensureBlueprintLightbox() {
        let dialog = document.getElementById("nb-bp-lightbox");
        if (dialog) return dialog;
        dialog = document.createElement("dialog");
        dialog.id = "nb-bp-lightbox";
        dialog.className = "nb-bp-lightbox";
        dialog.setAttribute("closedby", "any");
        dialog.setAttribute("aria-labelledby", "nb-bp-lightbox-title");
        dialog.innerHTML = `
            <div class="nb-bp-lightbox__header">
                <h2 id="nb-bp-lightbox-title" class="nb-bp-lightbox__title">Architecture Blueprint</h2>
                <div class="nb-bp-lightbox__tabs" hidden></div>
                <div class="nb-bp-lightbox__controls">
                    <button type="button" class="nb-bp-lb-btn nb-bp-lb-nav" data-lb-action="prev" aria-label="Previous blueprint" hidden>&larr; Prev</button>
                    <span class="nb-bp-lb-counter" hidden></span>
                    <button type="button" class="nb-bp-lb-btn nb-bp-lb-nav" data-lb-action="next" aria-label="Next blueprint" hidden>Next &rarr;</button>
                    <button type="button" class="nb-bp-lb-btn" data-lb-action="zoom-out" aria-label="Zoom out">&minus;</button>
                    <button type="button" class="nb-bp-lb-btn nb-bp-lb-zoom" data-lb-action="zoom-reset" aria-label="Reset zoom">100%</button>
                    <button type="button" class="nb-bp-lb-btn" data-lb-action="zoom-in" aria-label="Zoom in">+</button>
                    <a class="nb-bp-lb-btn nb-bp-lb-deep" href="#" hidden>📖 Deep Dive</a>
                    <button type="button" class="nb-bp-lb-btn nb-bp-lb-copy" data-lb-action="copy-link">🔗 Copy Link</button>
                    <a class="nb-bp-lb-btn nb-bp-lb-raw" href="#" target="_blank" rel="noopener noreferrer">↗ Raw SVG</a>
                    <form method="dialog" class="nb-bp-lb-close-form">
                        <button type="submit" class="nb-bp-lb-btn nb-bp-lightbox__close" autofocus aria-label="Close diagram viewer">&times;</button>
                    </form>
                </div>
            </div>
            <div class="nb-bp-lightbox__stage">
                <img class="nb-bp-lightbox__img" src="" alt="" draggable="false" />
            </div>
        `;
        document.body.appendChild(dialog);

        const imgEl = dialog.querySelector(".nb-bp-lightbox__img");
        const stageEl = dialog.querySelector(".nb-bp-lightbox__stage");
        const zoomLabel = dialog.querySelector(".nb-bp-lb-zoom");
        const prevBtn = dialog.querySelector('[data-lb-action="prev"]');
        const nextBtn = dialog.querySelector('[data-lb-action="next"]');
        const counterEl = dialog.querySelector(".nb-bp-lb-counter");
        const tabsEl = dialog.querySelector(".nb-bp-lightbox__tabs");
        const deepEl = dialog.querySelector(".nb-bp-lb-deep");
        const rawEl = dialog.querySelector(".nb-bp-lb-raw");
        const copyBtn = dialog.querySelector(".nb-bp-lb-copy");
        const titleEl = dialog.querySelector("#nb-bp-lightbox-title");

        let scale = 1;
        let panX = 0;
        let panY = 0;
        let dragging = false;
        let startX = 0;
        let startY = 0;
        let currentSvgs = [];
        let currentIdx = 0;
        let currentCopyUrl = "";
        let peerItems = [];
        let peerIdx = -1;

        const applyTransform = () => {
            if (imgEl) {
                imgEl.style.transform = `translate(${panX}px, ${panY}px) scale(${scale})`;
            }
            if (zoomLabel) {
                zoomLabel.textContent = `${Math.round(scale * 100)}%`;
            }
            if (stageEl && stageEl.classList) {
                stageEl.classList.toggle("is-zoomed", scale > 1.02);
            }
        };

        const resetView = () => {
            scale = 1;
            panX = 0;
            panY = 0;
            applyTransform();
        };

        const showSvgAt = (idx) => {
            if (!currentSvgs.length) return;
            currentIdx = Math.max(0, Math.min(idx, currentSvgs.length - 1));
            const src = currentSvgs[currentIdx];
            if (imgEl) {
                imgEl.setAttribute("src", src);
                imgEl.setAttribute("alt", titleEl ? titleEl.textContent : "Architecture Blueprint");
            }
            if (rawEl) rawEl.setAttribute("href", src);
            if (tabsEl) {
                tabsEl.querySelectorAll("button").forEach((btn, i) => {
                    const active = i === currentIdx;
                    btn.classList.toggle("is-active", active);
                    btn.setAttribute("aria-pressed", String(active));
                });
            }
            resetView();
        };

        const syncPeerNav = () => {
            const hasPeers = peerItems.length > 1 && peerIdx >= 0;
            if (prevBtn) prevBtn.hidden = !hasPeers;
            if (nextBtn) nextBtn.hidden = !hasPeers;
            if (counterEl) {
                counterEl.hidden = !hasPeers;
                if (hasPeers) counterEl.textContent = `${peerIdx + 1} / ${peerItems.length}`;
            }
        };

        const renderBlueprintOpts = (opts) => {
            const svgs = Array.isArray(opts.svgs) && opts.svgs.length ? opts.svgs : [];
            if (!svgs.length) return;
            currentSvgs = svgs;
            if (titleEl) titleEl.textContent = opts.title || "Architecture Blueprint";
            if (deepEl) {
                if (opts.deepUrl) {
                    deepEl.setAttribute("href", opts.deepUrl);
                    deepEl.hidden = false;
                } else {
                    deepEl.hidden = true;
                }
            }
            currentCopyUrl = opts.copyUrl || svgs[0];
            if (copyBtn) copyBtn.textContent = "🔗 Copy Link";

            if (tabsEl) {
                tabsEl.replaceChildren();
                if (svgs.length > 1) {
                    svgs.forEach((_s, i) => {
                        const b = document.createElement("button");
                        b.type = "button";
                        b.className = "nb-bp-lb-tab";
                        b.textContent = `Diagram ${i + 1}`;
                        b.setAttribute("aria-pressed", String(i === 0));
                        b.addEventListener("click", () => showSvgAt(i));
                        tabsEl.appendChild(b);
                    });
                    tabsEl.hidden = false;
                } else {
                    tabsEl.hidden = true;
                }
            }
            syncPeerNav();
            showSvgAt(0);
        };

        const stepPeer = (delta) => {
            if (peerItems.length <= 1 || peerIdx < 0) return;
            peerIdx = (peerIdx + delta + peerItems.length) % peerItems.length;
            renderBlueprintOpts(peerItems[peerIdx]);
        };

        dialog.__openBlueprint = (opts) => {
            peerItems = Array.isArray(opts.peerItems) ? opts.peerItems : [];
            peerIdx = typeof opts.peerIndex === "number" ? opts.peerIndex : -1;
            renderBlueprintOpts(opts);
            if (typeof dialog.showModal === "function") {
                dialog.showModal();
            } else {
                dialog.open = true;
            }
        };

        dialog.addEventListener("keydown", (e) => {
            if (!dialog.open || peerItems.length <= 1 || scale > 1.02) return;
            if (e.key === "ArrowLeft") {
                e.preventDefault();
                stepPeer(-1);
            } else if (e.key === "ArrowRight") {
                e.preventDefault();
                stepPeer(1);
            }
        });

        dialog.addEventListener("click", (e) => {
            const btn = e.target && e.target.closest ? e.target.closest("[data-lb-action]") : null;
            if (!btn) return;
            const act = btn.getAttribute("data-lb-action");
            if (act === "prev") {
                stepPeer(-1);
            } else if (act === "next") {
                stepPeer(1);
            } else if (act === "zoom-in") {
                scale = Math.min(4, +(scale + 0.35).toFixed(2));
                applyTransform();
            } else if (act === "zoom-out") {
                scale = Math.max(0.5, +(scale - 0.35).toFixed(2));
                if (scale <= 1) { panX = 0; panY = 0; }
                applyTransform();
            } else if (act === "zoom-reset") {
                resetView();
            } else if (act === "copy-link") {
                const absUrl = /^https?:\/\//.test(currentCopyUrl)
                    ? currentCopyUrl
                    : `${window.location.origin}${currentCopyUrl.startsWith("/") ? "" : "/"}${currentCopyUrl}`;
                if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
                    navigator.clipboard.writeText(absUrl).then(() => {
                        btn.textContent = "✅ Copied";
                        setTimeout(() => { btn.textContent = "🔗 Copy Link"; }, 1800);
                    }).catch(() => {});
                }
            }
        });

        if (deepEl) {
            deepEl.addEventListener("click", () => {
                if (typeof dialog.close === "function") dialog.close();
            });
        }

        if (stageEl) {
            stageEl.addEventListener("wheel", (e) => {
                if (!dialog.open) return;
                e.preventDefault();
                const delta = e.deltaY < 0 ? 0.2 : -0.2;
                scale = Math.max(0.5, Math.min(4, +(scale + delta).toFixed(2)));
                if (scale <= 1) { panX = 0; panY = 0; }
                applyTransform();
            });
            stageEl.addEventListener("pointerdown", (e) => {
                if (scale <= 1 || e.button !== 0) return;
                dragging = true;
                startX = e.clientX - panX;
                startY = e.clientY - panY;
                if (stageEl.setPointerCapture) stageEl.setPointerCapture(e.pointerId);
            });
            stageEl.addEventListener("pointermove", (e) => {
                if (!dragging) return;
                panX = e.clientX - startX;
                panY = e.clientY - startY;
                applyTransform();
            });
            const endDrag = () => { dragging = false; };
            stageEl.addEventListener("pointerup", endDrag);
            stageEl.addEventListener("pointercancel", endDrag);
        }

        // Light-dismiss fallback for browsers without <dialog closedby="any"> (e.g. Safari)
        if (typeof HTMLDialogElement !== "undefined" && !("closedBy" in HTMLDialogElement.prototype)) {
            let pressedOutside = false;
            const isOutside = (e) => {
                const r = dialog.getBoundingClientRect();
                return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
            };
            dialog.addEventListener("pointerdown", (e) => { pressedOutside = isOutside(e); });
            dialog.addEventListener("pointerup", (e) => {
                if (pressedOutside && isOutside(e) && typeof dialog.close === "function") dialog.close();
                pressedOutside = false;
            });
        }

        return dialog;
    }

    function readBlueprintCardData(card) {
        const rawSvgs = (card.getAttribute("data-svgs") || "").split("|").filter(Boolean);
        const titleEl = card.querySelector(".nb-bp-card__title");
        const title = card.getAttribute("data-bp-title") || (titleEl ? titleEl.textContent.trim() : "Architecture Blueprint");
        const deepUrl = card.getAttribute("data-deep-url") || "";
        return {
            svgs: rawSvgs,
            title,
            deepUrl,
            copyUrl: deepUrl || rawSvgs[0] || "",
        };
    }

    function bindBlueprintLightboxOnce() {
        if (window.__nbBpLightboxBound) return;
        window.__nbBpLightboxBound = true;
        document.addEventListener("click", (e) => {
            if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
            const target = e.target && e.target.closest
                ? e.target.closest(".nb-bp-card__visual, .nb-bp-card__action--svg, .devops-stack-link, .devops-stack-fullscreen")
                : null;
            if (!target) return;
            const href = target.getAttribute("href") || "";
            if (!href.toLowerCase().includes(".svg")) return;

            e.preventDefault();
            const card = target.closest(".nb-bp-card");
            const showcase = target.closest(".devops-stack-showcase");
            let svgs = [href];
            let title = "Architecture Blueprint";
            let deepUrl = "";
            let copyUrl = window.location.href;
            let peerItems = [];
            let peerIndex = -1;

            if (card) {
                const cd = readBlueprintCardData(card);
                if (cd.svgs.length) svgs = cd.svgs;
                title = cd.title;
                deepUrl = cd.deepUrl;
                copyUrl = cd.copyUrl || href;
                const gallery = card.closest(".nb-bp-gallery");
                if (gallery) {
                    const visibleCards = Array.from(gallery.querySelectorAll(".nb-bp-card"))
                        .filter(c => !c.classList.contains("nb-bp-hidden"));
                    peerIndex = visibleCards.indexOf(card);
                    peerItems = visibleCards.map(readBlueprintCardData);
                }
            } else if (showcase) {
                const found = [];
                showcase.querySelectorAll("a[href*='.svg'], img[src*='.svg']").forEach(el => {
                    const u = el.getAttribute("href") || el.getAttribute("src") || "";
                    if (u && !found.includes(u)) found.push(u);
                });
                if (found.length) svgs = found;
                const img = showcase.querySelector("img");
                let prev = showcase.previousElementSibling;
                while (prev && !/^H[2-4]$/.test(prev.tagName)) prev = prev.previousElementSibling;
                if (prev) {
                    const clone = prev.cloneNode(true);
                    if (clone.querySelectorAll) clone.querySelectorAll(".headerlink").forEach(a => a.remove());
                    title = (clone.textContent || "").trim() || title;
                    if (prev.id) copyUrl = `${window.location.pathname}#${prev.id}`;
                } else if (img && img.getAttribute("alt")) {
                    title = img.getAttribute("alt");
                }
            }

            const dialog = ensureBlueprintLightbox();
            if (dialog && typeof dialog.__openBlueprint === "function") {
                dialog.__openBlueprint({ svgs, title, deepUrl, copyUrl, peerItems, peerIndex });
            }
        });
    }

    // Interactive track filter bar & inline ▶ Play enhancer for /videos/ (v2-docs/videos/index.md).
    function initVideoHubCatalogFilter() {
        const controls = document.querySelector(".nb-vidhub-controls");
        if (!controls || controls.dataset.bound === "1") return;
        controls.dataset.bound = "1";

        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;

        const searchInput = controls.querySelector("#nb-vidhub-search");
        const searchClear = controls.querySelector("#nb-vidhub-clear");
        const domainSelect = controls.querySelector("#nb-vidhub-domain");
        const pillRow = controls.querySelector(".nb-vidhub-pill-row");
        const pills = Array.from(controls.querySelectorAll("[data-vh-filter]"));
        const cloudToolbar = controls.querySelector(".nb-vidhub-cloud-row");
        const cloudPills = Array.from(controls.querySelectorAll("[data-vh-cloud]"));
        const resetBtn = controls.querySelector("#nb-vidhub-reset");
        const shareCtrl = mountShareViewControl(resetBtn);
        const visibleEl = controls.querySelector("#nb-vidhub-visible");
        const totalEl = controls.querySelector("#nb-vidhub-total");
        const emptyEl = contentArea.querySelector("#nb-vidhub-empty");
        const emptyResetBtn = emptyEl ? emptyEl.querySelector("#nb-vidhub-empty-reset") : null;

        setupToolbarRovingTabindex(pillRow);
        setupToolbarRovingTabindex(cloudToolbar);

        const toSlug = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
        const CLOUD_PATTERNS = {
            azure: /\b(azure|aks|avm|bicep|entra|foundry|aro)\b/,
            aws: /\b(aws|eks|fargate|bedrock|karpenter|re:invent|cloudformation)\b/,
            gcp: /\b(gcp|google cloud|gke|vertex ai|cloud run|gemini cloud assist)\b/,
            openshift: /\b(openshift|aro|ocp|hypershift|red hat|rhbk|ossm)\b/,
            kubernetes: /\b(kubernetes|k8s|aks|eks|gke|kubecon|k3s|talos|rke2|nvke)\b/,
            "ai-mcp": /\b(mcp|agentic|ai agent|ai agents|sre agent|ops agent|llm|vllm|foundry|rag|okf|graphrag|skillevaluator)\b/,
            "ebpf-otel": /\b(ebpf|opentelemetry|otel|obi|cilium|grafana|alloy|prometheus|observability|datadog|slo|sli)\b/
        };

        const tables = Array.from(contentArea.querySelectorAll("table"));
        const rowsMeta = [];
        const domainMap = new Map();

        tables.forEach(table => {
            let prev = table.previousElementSibling;
            let sectionH2 = "";
            let sectionH2El = null;
            let sectionH3 = null;
            while (prev) {
                if (!sectionH3 && prev.tagName === "H3") sectionH3 = prev;
                if (prev.tagName === "H2") {
                    sectionH2El = prev;
                    sectionH2 = (prev.textContent || "").trim();
                    break;
                }
                prev = prev.previousElementSibling;
            }
            const h2Admonitions = [];
            if (sectionH2El) {
                let sib = sectionH2El.nextElementSibling;
                while (sib && sib.tagName !== "H2" && sib.tagName !== "H3" && sib.tagName !== "TABLE") {
                    if (sib.classList && sib.classList.contains("admonition")) {
                        h2Admonitions.push(sib);
                    }
                    sib = sib.nextElementSibling;
                }
            }
            const isVendorSection = sectionH2.includes("Official Cloud Vendor");
            const rawDomainLabel = isVendorSection
                ? "Official Cloud Vendor Courses"
                : (sectionH3 ? (sectionH3.textContent || "").trim() : sectionH2);
            const domainKey = toSlug(rawDomainLabel || "other");
            const tableRows = Array.from(table.querySelectorAll("tr"));

            tableRows.forEach(row => {
                if (row.querySelector("th")) return;
                const anchors = Array.from(row.querySelectorAll("a[href]"));
                let plistLink = null;
                let plistId = "";
                let hasBlueprint = false;

                anchors.forEach(a => {
                    const href = a.getAttribute("href") || "";
                    if (!plistLink && href.includes("youtube.com/playlist?list=")) {
                        const m = href.match(/[?&]list=([^&#]+)/);
                        if (m) {
                            plistLink = a;
                            plistId = m[1];
                        }
                    }
                    if (href.startsWith("/") && !href.startsWith("/videos/") && !href.startsWith("/v1/")) {
                        hasBlueprint = true;
                    }
                });

                if (!plistLink || !plistId) return;

                if (!row.querySelector(".v2-vidhub-play")) {
                    const playBtn = document.createElement("button");
                    playBtn.type = "button";
                    playBtn.className = "v2-inline-watch v2-vidhub-play";
                    playBtn.setAttribute("data-yt-embed", `https://www.youtube-nocookie.com/embed/videoseries?list=${plistId}`);
                    playBtn.setAttribute("data-yt-raw", plistLink.getAttribute("href") || "");
                    playBtn.setAttribute("data-yt-short", "0");
                    playBtn.setAttribute("data-yt-title", (plistLink.textContent || "Playlist").trim());
                    playBtn.textContent = "▶ Play";
                    if (plistLink.nextSibling) {
                        plistLink.parentNode.insertBefore(playBtn, plistLink.nextSibling);
                        plistLink.parentNode.insertBefore(document.createTextNode(" "), playBtn);
                    } else {
                        plistLink.parentNode.appendChild(document.createTextNode(" "));
                        plistLink.parentNode.appendChild(playBtn);
                    }
                }

                const cellEls = Array.from(row.querySelectorAll("td"));
                const rowText = (cellEls.length > 0 ? cellEls.map(c => c.textContent || "").join(" ") : (row.textContent || "")).toLowerCase();
                const fullText = `${rowText} ${(rawDomainLabel || "").toLowerCase()}`;
                const clouds = new Set();
                Object.keys(CLOUD_PATTERNS).forEach(ck => {
                    if (CLOUD_PATTERNS[ck].test(fullText)) clouds.add(ck);
                });
                if (!domainMap.has(domainKey)) {
                    domainMap.set(domainKey, { label: rawDomainLabel, count: 0 });
                }
                domainMap.get(domainKey).count++;

                rowsMeta.push({
                    row,
                    table,
                    sectionH2El,
                    h2Admonitions,
                    sectionH3,
                    domainKey,
                    clouds,
                    text: fullText,
                    isVendor: isVendorSection,
                    isNubenetes: !isVendorSection,
                    isPodcast: plistId === "PLBMAtCXWYfZA" || plistId === "PLB-3xSV3dAoU" || rowText.includes("podcast"),
                    isSpanish: /\[spanish\b|español/i.test(rowText),
                    hasBlueprint
                });
            });
        });

        if (domainSelect && domainMap.size > 0) {
            const firstOpt = document.createElement("option");
            firstOpt.value = "all";
            firstOpt.textContent = `All ${domainMap.size} Engineering Domains (${rowsMeta.length})`;
            const opts = [firstOpt];
            domainMap.forEach((info, key) => {
                const o = document.createElement("option");
                o.value = key;
                o.textContent = `${info.label} (${info.count})`;
                opts.push(o);
            });
            domainSelect.replaceChildren(...opts);
        }

        if (totalEl) totalEl.textContent = String(rowsMeta.length);
        const validFilters = new Set(["all", "nubenetes", "vendor", "podcast", "spanish", "blueprint"]);
        const validClouds = new Set(["all", ...Object.keys(CLOUD_PATTERNS)]);
        let activeFilter = "all";
        let activeCloud = "all";
        let activeDomain = "all";

        const matchesFilterKey = (item, key) => {
            if (key === "nubenetes") return item.isNubenetes;
            if (key === "vendor") return item.isVendor;
            if (key === "podcast") return item.isPodcast;
            if (key === "spanish") return item.isSpanish;
            if (key === "blueprint") return item.hasBlueprint;
            return true;
        };

        const matchesCloudKey = (item, key) => key === "all" || (item.clouds && item.clouds.has(key));
        const matchesDomainKey = (item, key) => key === "all" || item.domainKey === key;

        const syncUrl = (q) => {
            try {
                const url = new URL(window.location.href);
                if (q) url.searchParams.set("q", q);
                else url.searchParams.delete("q");
                if (activeFilter !== "all") url.searchParams.set("filter", activeFilter);
                else url.searchParams.delete("filter");
                if (activeCloud !== "all") url.searchParams.set("cloud", activeCloud);
                else url.searchParams.delete("cloud");
                if (activeDomain !== "all") url.searchParams.set("domain", activeDomain);
                else url.searchParams.delete("domain");
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore sandboxed history errors.
            }
        };

        const applyCatalogFilter = (pushUrl = true) => {
            const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
            if (searchClear) searchClear.hidden = !q;

            // Update per-pill counts scoped to active search + domain + other group.
            pills.forEach(p => {
                const key = p.getAttribute("data-vh-filter") || "all";
                const cntEl = p.querySelector(".v2-pill-count");
                let cnt = 0;
                rowsMeta.forEach(item => {
                    if (matchesSearchTokens(item.text, q) && matchesDomainKey(item, activeDomain) && matchesCloudKey(item, activeCloud) && matchesFilterKey(item, key)) cnt++;
                });
                if (cntEl) cntEl.textContent = String(cnt);
                p.classList.toggle("v2-pill--zero", cnt === 0 && key !== activeFilter);
            });

            cloudPills.forEach(p => {
                const key = p.getAttribute("data-vh-cloud") || "all";
                const cntEl = p.querySelector(".v2-pill-count");
                let cnt = 0;
                rowsMeta.forEach(item => {
                    if (matchesSearchTokens(item.text, q) && matchesDomainKey(item, activeDomain) && matchesFilterKey(item, activeFilter) && matchesCloudKey(item, key)) cnt++;
                });
                if (cntEl) cntEl.textContent = String(cnt);
                p.classList.toggle("v2-pill--zero", cnt === 0 && key !== activeCloud);
            });

            let visibleCount = 0;
            const tableVisible = new Map();
            const headingTables = new Map();
            const h2Tables = new Map();
            const h2Admos = new Map();

            rowsMeta.forEach(item => {
                const okQ = matchesSearchTokens(item.text, q);
                const okF = matchesFilterKey(item, activeFilter);
                const okC = matchesCloudKey(item, activeCloud);
                const okD = matchesDomainKey(item, activeDomain);
                const show = okQ && okF && okC && okD;
                item.row.classList.toggle("v2-filtered-hidden", !show);
                if (show) {
                    visibleCount++;
                    tableVisible.set(item.table, (tableVisible.get(item.table) || 0) + 1);
                } else if (!tableVisible.has(item.table)) {
                    tableVisible.set(item.table, 0);
                }
                if (item.sectionH3) {
                    if (!headingTables.has(item.sectionH3)) headingTables.set(item.sectionH3, new Set());
                    headingTables.get(item.sectionH3).add(item.table);
                }
                if (item.sectionH2El) {
                    if (!h2Tables.has(item.sectionH2El)) h2Tables.set(item.sectionH2El, new Set());
                    h2Tables.get(item.sectionH2El).add(item.table);
                    if (!h2Admos.has(item.sectionH2El)) h2Admos.set(item.sectionH2El, item.h2Admonitions || []);
                }
            });

            tableVisible.forEach((cnt, table) => {
                table.classList.toggle("v2-filtered-hidden", cnt === 0);
            });
            headingTables.forEach((tblSet, h3) => {
                const anyVis = Array.from(tblSet).some(t => (tableVisible.get(t) || 0) > 0);
                h3.classList.toggle("v2-filtered-hidden", !anyVis);
            });
            h2Tables.forEach((tblSet, h2) => {
                const anyVis = Array.from(tblSet).some(t => (tableVisible.get(t) || 0) > 0);
                h2.classList.toggle("v2-filtered-hidden", !anyVis);
                (h2Admos.get(h2) || []).forEach(adm => {
                    adm.classList.toggle("v2-filtered-hidden", !anyVis);
                });
            });

            if (visibleEl) visibleEl.textContent = String(visibleCount);
            const hasActiveFilter = Boolean(q || activeFilter !== "all" || activeCloud !== "all" || activeDomain !== "all");
            if (resetBtn) resetBtn.hidden = !hasActiveFilter;
            shareCtrl.sync(hasActiveFilter);
            if (emptyEl) emptyEl.hidden = visibleCount !== 0;
            syncSearchRescue(emptyEl, searchInput ? searchInput.value : "", visibleCount, "videos");
            if (typeof window.__nbSyncPageToc === "function") window.__nbSyncPageToc();
            if (pushUrl) syncUrl(q);
        };

        const syncPills = () => {
            pills.forEach(p => {
                const key = p.getAttribute("data-vh-filter") || "all";
                const isAct = key === activeFilter;
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
            cloudPills.forEach(p => {
                const key = p.getAttribute("data-vh-cloud") || "all";
                const isAct = key === activeCloud;
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
        };

        const resetAll = () => {
            activeFilter = "all";
            activeCloud = "all";
            activeDomain = "all";
            if (domainSelect) domainSelect.value = "all";
            if (searchInput) {
                searchInput.value = "";
                searchInput.focus();
            }
            syncPills();
            applyCatalogFilter(true);
        };

        // Restore shareable URL state (?q=&filter=&cloud=&domain=).
        try {
            const params = new URLSearchParams(window.location.search);
            const initQ = (params.get("q") || "").trim();
            const initF = (params.get("filter") || "").trim().toLowerCase();
            const initC = (params.get("cloud") || "").trim().toLowerCase();
            const initD = (params.get("domain") || "").trim().toLowerCase();
            if (initQ && searchInput) searchInput.value = initQ;
            if (initF && validFilters.has(initF)) activeFilter = initF;
            if (initC && validClouds.has(initC)) activeCloud = initC;
            if (initD && domainMap.has(initD)) {
                activeDomain = initD;
                if (domainSelect) domainSelect.value = initD;
            }
        } catch (_) {
            // Ignore URL parsing errors.
        }
        syncPills();

        if (searchInput) {
            searchInput.addEventListener("input", () => applyCatalogFilter(true));
            searchInput.addEventListener("keydown", (e) => {
                if (e.key === "Escape" && searchInput.value) {
                    e.preventDefault();
                    searchInput.value = "";
                    applyCatalogFilter(true);
                }
            });
        }
        if (searchClear) {
            searchClear.addEventListener("click", () => {
                if (searchInput) {
                    searchInput.value = "";
                    searchInput.focus();
                }
                applyCatalogFilter(true);
            });
        }
        if (domainSelect) {
            domainSelect.addEventListener("change", () => {
                activeDomain = domainSelect.value || "all";
                applyCatalogFilter(true);
            });
        }
        pills.forEach(p => {
            p.addEventListener("click", () => {
                activeFilter = p.getAttribute("data-vh-filter") || "all";
                syncPills();
                applyCatalogFilter(true);
            });
        });
        cloudPills.forEach(p => {
            p.addEventListener("click", () => {
                activeCloud = p.getAttribute("data-vh-cloud") || "all";
                syncPills();
                applyCatalogFilter(true);
            });
        });
        if (resetBtn) resetBtn.addEventListener("click", resetAll);
        if (emptyResetBtn) emptyResetBtn.addEventListener("click", resetAll);
        applyCatalogFilter(false);
    }

    // Instant search & dimension filter across both heatmap tiles and directory cards on /topic-map/.
    function initTopicMapFilter() {
        const controls = document.querySelector(".nb-tm-controls");
        if (!controls || controls.dataset.bound === "1") return;
        controls.dataset.bound = "1";

        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;

        const searchInput = controls.querySelector("#nb-tm-search");
        const searchClear = controls.querySelector("#nb-tm-clear");
        const pillToolbar = controls.querySelector(".nb-tm-pills");
        const pills = Array.from(controls.querySelectorAll("[data-tm-dim]"));
        const visibleEl = controls.querySelector("#nb-tm-visible");
        const totalEl = controls.querySelector("#nb-tm-total");
        const resetBtn = controls.querySelector("#nb-tm-reset");
        const shareCtrl = mountShareViewControl(resetBtn);
        const emptyEl = contentArea.querySelector("#nb-tm-empty");
        const emptyResetBtn = emptyEl ? emptyEl.querySelector("#nb-tm-empty-reset") : null;

        setupToolbarRovingTabindex(pillToolbar);

        const heatContainer = contentArea.querySelector(".topic-heatmap");
        const heatRows = Array.from(contentArea.querySelectorAll(".topic-heatmap__row"));
        const dirGrid = contentArea.querySelector(".topic-map-grid");
        const dirSections = Array.from(contentArea.querySelectorAll(".topic-map-dim"));

        let heatHeading = null;
        let heatIntro = null;
        if (heatContainer) {
            let p = heatContainer.previousElementSibling;
            while (p) {
                if (!heatIntro && p.tagName === "P") heatIntro = p;
                if (p.tagName === "H2") { heatHeading = p; break; }
                p = p.previousElementSibling;
            }
        }
        let dirHeading = null;
        if (dirGrid) {
            let p = dirGrid.previousElementSibling;
            while (p) {
                if (p.tagName === "H2") { dirHeading = p; break; }
                p = p.previousElementSibling;
            }
        }

        const heatItems = [];
        heatRows.forEach(row => {
            const dim = row.getAttribute("data-dim") || (row.querySelector(".topic-heatmap__dim") ? (row.querySelector(".topic-heatmap__dim").textContent || "").trim() : "");
            const cells = Array.from(row.querySelectorAll(".topic-heatcell"));
            cells.forEach(cell => {
                const href = cell.getAttribute("href") || "";
                const slug = href.replace(/^\/|\/$/g, "");
                const title = (cell.textContent || "").trim();
                heatItems.push({ el: cell, row, dim, text: `${title} ${slug} ${dim}`.toLowerCase() });
            });
        });

        const dirItems = [];
        dirSections.forEach(sec => {
            const dim = sec.getAttribute("data-dim") || (sec.querySelector("h2") ? (sec.querySelector("h2").textContent || "").trim() : "");
            const lis = Array.from(sec.querySelectorAll("li"));
            lis.forEach(li => {
                const link = li.querySelector("a[href]");
                const href = link ? (link.getAttribute("href") || "") : "";
                const slug = href.replace(/^\.\/|\.md$/g, "");
                const title = (li.textContent || "").trim();
                dirItems.push({ el: li, section: sec, dim, text: `${title} ${slug} ${dim}`.toLowerCase() });
            });
        });

        const totalCount = dirItems.length > 0 ? dirItems.length : heatItems.length;
        if (totalEl) totalEl.textContent = String(totalCount);

        const validDims = new Set(pills.map(p => p.getAttribute("data-tm-dim") || "all"));
        const metricBar = controls.querySelector(".nb-tm-metric-bar");
        const metricBtns = Array.from(controls.querySelectorAll("[data-tm-metric]"));
        const legendLo = contentArea.querySelector("#nb-tm-legend-lo");
        const legendHi = contentArea.querySelector("#nb-tm-legend-hi");
        const validMetrics = new Set(["volume", "fresh", "cncf", "blueprints"]);
        setupToolbarRovingTabindex(metricBar);
        let activeDim = "all";
        let activeMetric = "volume";

        const applyHeatmapMetric = () => {
            metricBtns.forEach(btn => {
                const isAct = (btn.getAttribute("data-tm-metric") || "volume") === activeMetric;
                btn.setAttribute("aria-pressed", String(isAct));
            });
            if (legendLo && legendHi) {
                if (activeMetric === "fresh") { legendLo.textContent = "0%"; legendHi.textContent = "100% fresh"; }
                else if (activeMetric === "cncf") { legendLo.textContent = "0"; legendHi.textContent = "Most CNCF"; }
                else if (activeMetric === "blueprints") { legendLo.textContent = "0"; legendHi.textContent = "Most SVGs"; }
                else { legendLo.textContent = "Fewer"; legendHi.textContent = "More"; }
            }
            const vals = heatItems.map(item => {
                const el = item.el;
                if (activeMetric === "fresh") return parseInt(el.getAttribute("data-fresh-pct") || "0", 10) || 0;
                if (activeMetric === "cncf") return parseInt(el.getAttribute("data-cncf") || "0", 10) || 0;
                if (activeMetric === "blueprints") return parseInt(el.getAttribute("data-bps") || "0", 10) || 0;
                return parseInt(el.getAttribute("data-count") || "0", 10) || 0;
            });
            const posVals = vals.filter(v => v > 0);
            const minV = posVals.length ? Math.min(...posVals) : 1;
            const maxV = posVals.length ? Math.max(...posVals) : 1;
            const logMin = Math.log(minV);
            const logMax = Math.log(maxV);

            heatItems.forEach((item, idx) => {
                const el = item.el;
                const val = vals[idx];
                let lvl = 1;
                if (activeMetric === "fresh") {
                    lvl = val <= 0 ? 1 : Math.min(6, Math.max(1, 1 + Math.round((val / 100) * 5)));
                } else if (val > 0) {
                    lvl = logMax === logMin ? 4 : Math.min(6, Math.max(1, 1 + Math.round(((Math.log(val) - logMin) / (logMax - logMin)) * 5)));
                }
                for (let k = 1; k <= 6; k++) el.classList.remove(`th-${k}`);
                el.classList.add(`th-${lvl}`);
                const numEl = el.querySelector(".topic-heatcell__n");
                if (numEl) {
                    if (activeMetric === "fresh") numEl.textContent = `${val}%`;
                    else if (activeMetric === "cncf") numEl.textContent = val > 0 ? `${val} CNCF` : "0";
                    else if (activeMetric === "blueprints") numEl.textContent = val > 0 ? `${val} BP` : "0";
                    else numEl.textContent = String(val);
                }
            });
        };

        const syncUrl = (q) => {
            try {
                const url = new URL(window.location.href);
                if (q) url.searchParams.set("q", q);
                else url.searchParams.delete("q");
                if (activeDim !== "all") url.searchParams.set("dim", activeDim);
                else url.searchParams.delete("dim");
                if (activeMetric !== "volume") url.searchParams.set("metric", activeMetric);
                else url.searchParams.delete("metric");
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore sandboxed history errors.
            }
        };

        const syncPills = () => {
            pills.forEach(p => {
                const key = p.getAttribute("data-tm-dim") || "all";
                const isAct = key === activeDim;
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
        };

        const applyFilter = (pushUrl = true) => {
            const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
            if (searchClear) searchClear.hidden = !q;

            // Update per-dimension counts based on current search query.
            const countPool = dirItems.length > 0 ? dirItems : heatItems;
            pills.forEach(p => {
                const key = p.getAttribute("data-tm-dim") || "all";
                const cntEl = p.querySelector(".v2-pill-count");
                let cnt = 0;
                countPool.forEach(it => {
                    if ((key === "all" || it.dim === key) && matchesSearchTokens(it.text, q)) cnt++;
                });
                if (cntEl) cntEl.textContent = String(cnt);
                p.classList.toggle("v2-pill--zero", cnt === 0 && key !== activeDim);
            });

            // Filter heatmap tiles & hide empty rows.
            const rowVis = new Map();
            let totalHeatVis = 0;
            heatItems.forEach(it => {
                const show = (activeDim === "all" || it.dim === activeDim) && matchesSearchTokens(it.text, q);
                it.el.classList.toggle("v2-filtered-hidden", !show);
                if (show) {
                    totalHeatVis++;
                    rowVis.set(it.row, (rowVis.get(it.row) || 0) + 1);
                } else if (!rowVis.has(it.row)) {
                    rowVis.set(it.row, 0);
                }
            });
            heatRows.forEach(row => {
                row.classList.toggle("v2-filtered-hidden", (rowVis.get(row) || 0) === 0);
            });
            if (heatContainer) heatContainer.classList.toggle("v2-filtered-hidden", totalHeatVis === 0);
            if (heatHeading) heatHeading.classList.toggle("v2-filtered-hidden", totalHeatVis === 0);
            if (heatIntro) heatIntro.classList.toggle("v2-filtered-hidden", totalHeatVis === 0);

            // Filter directory items & hide empty sections.
            const secVis = new Map();
            let totalDirVis = 0;
            dirItems.forEach(it => {
                const show = (activeDim === "all" || it.dim === activeDim) && matchesSearchTokens(it.text, q);
                it.el.classList.toggle("v2-filtered-hidden", !show);
                if (show) {
                    totalDirVis++;
                    secVis.set(it.section, (secVis.get(it.section) || 0) + 1);
                } else if (!secVis.has(it.section)) {
                    secVis.set(it.section, 0);
                }
            });
            dirSections.forEach(sec => {
                sec.classList.toggle("v2-filtered-hidden", (secVis.get(sec) || 0) === 0);
            });
            const visibleCount = dirItems.length > 0 ? totalDirVis : totalHeatVis;
            if (dirGrid) dirGrid.classList.toggle("v2-filtered-hidden", totalDirVis === 0);
            if (dirHeading) dirHeading.classList.toggle("v2-filtered-hidden", totalDirVis === 0);

            if (visibleEl) visibleEl.textContent = String(visibleCount);
            const hasActiveFilter = Boolean(q || activeDim !== "all");
            if (resetBtn) resetBtn.hidden = !hasActiveFilter;
            shareCtrl.sync(hasActiveFilter);
            if (emptyEl) emptyEl.hidden = visibleCount !== 0;
            syncSearchRescue(emptyEl, searchInput ? searchInput.value : "", visibleCount, "topic-map");
            if (typeof window.__nbSyncPageToc === "function") window.__nbSyncPageToc();
            if (pushUrl) syncUrl(q);
        };

        const resetAll = () => {
            activeDim = "all";
            if (searchInput) {
                searchInput.value = "";
                searchInput.focus();
            }
            syncPills();
            applyFilter(true);
        };

        try {
            const params = new URLSearchParams(window.location.search);
            const initQ = (params.get("q") || "").trim();
            const initDim = (params.get("dim") || "").trim();
            const initMetric = (params.get("metric") || "").trim();
            if (initQ && searchInput) searchInput.value = initQ;
            if (initDim && validDims.has(initDim)) activeDim = initDim;
            if (initMetric && validMetrics.has(initMetric)) activeMetric = initMetric;
        } catch (_) {
            // Ignore URL errors.
        }
        syncPills();
        applyHeatmapMetric();

        metricBtns.forEach(btn => {
            btn.addEventListener("click", () => {
                const nextMetric = btn.getAttribute("data-tm-metric") || "volume";
                if (!validMetrics.has(nextMetric)) return;
                activeMetric = nextMetric;
                applyHeatmapMetric();
                syncUrl((searchInput ? searchInput.value : "").trim().toLowerCase());
            });
        });

        if (searchInput) {
            searchInput.addEventListener("input", () => applyFilter(true));
            searchInput.addEventListener("keydown", (e) => {
                if (e.key === "Escape" && searchInput.value) {
                    e.preventDefault();
                    searchInput.value = "";
                    applyFilter(true);
                }
            });
        }
        if (searchClear) {
            searchClear.addEventListener("click", () => {
                if (searchInput) {
                    searchInput.value = "";
                    searchInput.focus();
                }
                applyFilter(true);
            });
        }
        pills.forEach(p => {
            p.addEventListener("click", () => {
                activeDim = p.getAttribute("data-tm-dim") || "all";
                syncPills();
                applyFilter(true);
            });
        });
        if (resetBtn) resetBtn.addEventListener("click", resetAll);
        if (emptyResetBtn) emptyResetBtn.addEventListener("click", resetAll);
        applyFilter(false);
    }

    // Instant keyword & impact-tier filter for /tech-digest/ and /industry-digest/.
    function initDigestFilter() {
        const controls = document.querySelector(".nb-digest-controls");
        if (!controls || controls.dataset.bound === "1") return;
        controls.dataset.bound = "1";

        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;

        const searchInput = controls.querySelector("#nb-digest-search");
        const searchClear = controls.querySelector("#nb-digest-clear");
        const pillToolbar = controls.querySelector(".nb-digest-pills");
        const pills = Array.from(controls.querySelectorAll("[data-digest-impact]"));
        const visibleEl = controls.querySelector("#nb-digest-visible");
        const totalEl = controls.querySelector("#nb-digest-total");
        const resetBtn = controls.querySelector("#nb-digest-reset");
        const shareCtrl = mountShareViewControl(resetBtn);
        const emptyEl = contentArea.querySelector("#nb-digest-empty");
        const emptyResetBtn = emptyEl ? emptyEl.querySelector("#nb-digest-empty-reset") : null;

        setupToolbarRovingTabindex(pillToolbar);

        const tables = Array.from(contentArea.querySelectorAll("table"));
        const rowsMeta = [];

        tables.forEach(table => {
            const tabbedSet = typeof table.closest === "function" ? table.closest(".tabbed-set") : null;
            let anchor = tabbedSet || table;
            let sectionH2El = null;
            let sectionTitle = "";
            while (anchor && anchor !== contentArea) {
                let prev = anchor.previousElementSibling;
                while (prev) {
                    if (prev.tagName === "H2") {
                        sectionH2El = prev;
                        sectionTitle = (prev.textContent || "").trim();
                        break;
                    }
                    prev = prev.previousElementSibling;
                }
                if (sectionH2El) break;
                anchor = anchor.parentElement;
            }

            Array.from(table.querySelectorAll("tr")).forEach(tr => {
                if (tr.querySelector("th")) return;
                const rowText = (tr.textContent || "").toLowerCase();
                let impact = "medium";
                if (rowText.includes("🔴") || /\bcritical\b/.test(rowText)) impact = "critical";
                else if (rowText.includes("🟡") || /\bhigh\b/.test(rowText)) impact = "high";
                rowsMeta.push({
                    row: tr,
                    table,
                    tabbedSet,
                    sectionH2El,
                    impact,
                    text: `${rowText} ${sectionTitle.toLowerCase()}`
                });
            });
        });

        if (totalEl) totalEl.textContent = String(rowsMeta.length);
        const validImpacts = new Set(["all", "critical", "high", "medium"]);
        let activeImpact = "all";

        const syncUrl = (q) => {
            try {
                const url = new URL(window.location.href);
                if (q) url.searchParams.set("q", q);
                else url.searchParams.delete("q");
                if (activeImpact !== "all") url.searchParams.set("impact", activeImpact);
                else url.searchParams.delete("impact");
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore sandboxed history errors.
            }
        };

        const syncPills = () => {
            pills.forEach(p => {
                const key = p.getAttribute("data-digest-impact") || "all";
                const isAct = key === activeImpact;
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
        };

        const applyFilter = (pushUrl = true) => {
            const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
            if (searchClear) searchClear.hidden = !q;

            pills.forEach(p => {
                const key = p.getAttribute("data-digest-impact") || "all";
                const cntEl = p.querySelector(".v2-pill-count");
                let cnt = 0;
                rowsMeta.forEach(it => {
                    if ((key === "all" || it.impact === key) && matchesSearchTokens(it.text, q)) cnt++;
                });
                if (cntEl) cntEl.textContent = String(cnt);
                p.classList.toggle("v2-pill--zero", cnt === 0 && key !== activeImpact);
            });

            let visibleCount = 0;
            const tableVis = new Map();
            const h2Tables = new Map();
            const h2Tabbed = new Map();

            rowsMeta.forEach(it => {
                const okQ = matchesSearchTokens(it.text, q);
                const okI = activeImpact === "all" || it.impact === activeImpact;
                const show = okQ && okI;
                it.row.classList.toggle("v2-filtered-hidden", !show);
                if (show) {
                    visibleCount++;
                    tableVis.set(it.table, (tableVis.get(it.table) || 0) + 1);
                } else if (!tableVis.has(it.table)) {
                    tableVis.set(it.table, 0);
                }
                if (it.sectionH2El) {
                    if (!h2Tables.has(it.sectionH2El)) h2Tables.set(it.sectionH2El, new Set());
                    h2Tables.get(it.sectionH2El).add(it.table);
                    if (it.tabbedSet) h2Tabbed.set(it.sectionH2El, it.tabbedSet);
                }
            });

            tableVis.forEach((cnt, table) => {
                table.classList.toggle("v2-filtered-hidden", cnt === 0);
            });
            h2Tables.forEach((tblSet, h2) => {
                const anyVis = Array.from(tblSet).some(t => (tableVis.get(t) || 0) > 0);
                h2.classList.toggle("v2-filtered-hidden", !anyVis);
                const ts = h2Tabbed.get(h2);
                if (ts) ts.classList.toggle("v2-filtered-hidden", !anyVis);
            });

            if (visibleEl) visibleEl.textContent = String(visibleCount);
            const hasActiveFilter = Boolean(q || activeImpact !== "all");
            if (resetBtn) resetBtn.hidden = !hasActiveFilter;
            shareCtrl.sync(hasActiveFilter);
            if (emptyEl) emptyEl.hidden = visibleCount !== 0;
            syncSearchRescue(emptyEl, searchInput ? searchInput.value : "", visibleCount, "digest");
            if (typeof window.__nbSyncPageToc === "function") window.__nbSyncPageToc();
            if (pushUrl) syncUrl(q);
        };

        const resetAll = () => {
            activeImpact = "all";
            if (searchInput) {
                searchInput.value = "";
                searchInput.focus();
            }
            syncPills();
            applyFilter(true);
        };

        try {
            const params = new URLSearchParams(window.location.search);
            const initQ = (params.get("q") || "").trim();
            const initImpact = (params.get("impact") || "").trim().toLowerCase();
            if (initQ && searchInput) searchInput.value = initQ;
            if (initImpact && validImpacts.has(initImpact)) activeImpact = initImpact;
        } catch (_) {
            // Ignore URL errors.
        }
        syncPills();

        if (searchInput) {
            searchInput.addEventListener("input", () => applyFilter(true));
            searchInput.addEventListener("keydown", (e) => {
                if (e.key === "Escape" && searchInput.value) {
                    e.preventDefault();
                    searchInput.value = "";
                    applyFilter(true);
                }
            });
        }
        if (searchClear) {
            searchClear.addEventListener("click", () => {
                if (searchInput) {
                    searchInput.value = "";
                    searchInput.focus();
                }
                applyFilter(true);
            });
        }
        pills.forEach(p => {
            p.addEventListener("click", () => {
                activeImpact = p.getAttribute("data-digest-impact") || "all";
                syncPills();
                applyFilter(true);
            });
        });
        if (resetBtn) resetBtn.addEventListener("click", resetAll);
        if (emptyResetBtn) emptyResetBtn.addEventListener("click", resetAll);
        applyFilter(false);
    }

    // Instant tag-name search & taxonomy-kind filter for /tags/ (v2-docs/tags.md).
    function initTagsIndexFilter() {
        const controls = document.querySelector(".nb-tags-controls");
        if (!controls || controls.dataset.bound === "1") return;
        controls.dataset.bound = "1";

        const contentArea = document.querySelector(".md-content__inner");
        if (!contentArea) return;

        const searchInput = controls.querySelector("#nb-tags-search");
        const searchClear = controls.querySelector("#nb-tags-clear");
        const pillToolbar = controls.querySelector(".nb-tags-pills");
        const pills = Array.from(controls.querySelectorAll("[data-tag-filter]"));
        const visibleEl = controls.querySelector("#nb-tags-visible");
        const totalEl = controls.querySelector("#nb-tags-total");
        const resetBtn = controls.querySelector("#nb-tags-reset");
        const shareCtrl = mountShareViewControl(resetBtn);
        const emptyEl = contentArea.querySelector("#nb-tags-empty");
        const emptyResetBtn = emptyEl ? emptyEl.querySelector("#nb-tags-empty-reset") : null;

        setupToolbarRovingTabindex(pillToolbar);

        const heatContainer = contentArea.querySelector(".v2-tag-heatmap");
        const heatTags = Array.from(contentArea.querySelectorAll(".v2-heat-tag"));
        const sections = Array.from(contentArea.querySelectorAll(".v2-tag-section"));

        // Capture intermediate TOC nodes between the heatmap and the first .v2-tag-section
        // so active filters jump results right below the heatmap.
        const tocNodes = [];
        if (heatContainer) {
            let sib = heatContainer.nextElementSibling;
            while (sib && !(sib.classList && sib.classList.contains("v2-tag-section"))) {
                tocNodes.push(sib);
                sib = sib.nextElementSibling;
            }
        }
        let heatHeading = null;
        let heatIntro = null;
        if (heatContainer) {
            let p = heatContainer.previousElementSibling;
            while (p && !(p.classList && p.classList.contains("nb-tags-controls"))) {
                if (!heatIntro && p.tagName === "P") heatIntro = p;
                if (p.tagName === "H2") { heatHeading = p; break; }
                p = p.previousElementSibling;
            }
        }

        const sectionMeta = sections.map(sec => {
            const slug = sec.getAttribute("data-tag-slug") || "";
            const kind = sec.getAttribute("data-tag-kind") || "domain";
            const name = sec.getAttribute("data-tag-name") || (sec.querySelector("h2") ? (sec.querySelector("h2").textContent || "").trim().toLowerCase() : slug);
            return {
                el: sec,
                slug,
                kind,
                details: sec.querySelector("details"),
                text: `${name} ${slug.replace(/-/g, " ")} ${kind}`.toLowerCase()
            };
        });

        const heatMeta = heatTags.map(a => {
            const href = a.getAttribute("href") || "";
            const slug = a.getAttribute("data-tag-slug") || href.replace(/^#/, "");
            const kind = a.getAttribute("data-tag-kind") || "domain";
            const name = (a.textContent || "").replace(/\d+$/, "").trim().toLowerCase();
            return {
                el: a,
                slug,
                kind,
                text: `${name} ${slug.replace(/-/g, " ")} ${kind}`.toLowerCase()
            };
        });

        if (totalEl) totalEl.textContent = String(sectionMeta.length);
        const validKinds = new Set(["all", "maturity", "domain", "language"]);
        let activeKind = "all";

        const syncUrl = (q) => {
            try {
                const url = new URL(window.location.href);
                if (q) url.searchParams.set("q", q);
                else url.searchParams.delete("q");
                if (activeKind !== "all") url.searchParams.set("kind", activeKind);
                else url.searchParams.delete("kind");
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {
                // Ignore sandboxed history errors.
            }
        };

        const syncPills = () => {
            pills.forEach(p => {
                const key = p.getAttribute("data-tag-filter") || "all";
                const isAct = key === activeKind;
                p.classList.toggle("active", isAct);
                p.setAttribute("aria-pressed", String(isAct));
            });
        };

        const applyFilter = (pushUrl = true) => {
            const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
            if (searchClear) searchClear.hidden = !q;

            pills.forEach(p => {
                const key = p.getAttribute("data-tag-filter") || "all";
                const cntEl = p.querySelector(".v2-pill-count");
                let cnt = 0;
                sectionMeta.forEach(it => {
                    if ((key === "all" || it.kind === key) && matchesSearchTokens(it.text, q)) cnt++;
                });
                if (cntEl) cntEl.textContent = String(cnt);
                p.classList.toggle("v2-pill--zero", cnt === 0 && key !== activeKind);
            });

            const isFiltering = Boolean(q) || activeKind !== "all";
            let visibleCount = 0;
            const matchedSections = [];

            sectionMeta.forEach(it => {
                const show = (activeKind === "all" || it.kind === activeKind) && matchesSearchTokens(it.text, q);
                it.el.classList.toggle("v2-filtered-hidden", !show);
                if (show) {
                    visibleCount++;
                    matchedSections.push(it);
                }
            });

            heatMeta.forEach(it => {
                const show = (activeKind === "all" || it.kind === activeKind) && matchesSearchTokens(it.text, q);
                it.el.classList.toggle("v2-filtered-hidden", !show);
            });

            if (q && matchedSections.length >= 1 && matchedSections.length <= 3) {
                matchedSections.forEach(it => {
                    if (it.details) it.details.open = true;
                });
            }

            if (heatContainer) heatContainer.classList.toggle("v2-filtered-hidden", visibleCount === 0);
            if (heatHeading) heatHeading.classList.toggle("v2-filtered-hidden", visibleCount === 0);
            if (heatIntro) heatIntro.classList.toggle("v2-filtered-hidden", visibleCount === 0);
            tocNodes.forEach(node => node.classList.toggle("v2-filtered-hidden", isFiltering));

            if (visibleEl) visibleEl.textContent = String(visibleCount);
            if (resetBtn) resetBtn.hidden = !isFiltering;
            shareCtrl.sync(isFiltering);
            if (emptyEl) emptyEl.hidden = visibleCount !== 0;
            syncSearchRescue(emptyEl, searchInput ? searchInput.value : "", visibleCount, "tags");
            if (typeof window.__nbSyncPageToc === "function") window.__nbSyncPageToc();
            if (pushUrl) syncUrl(q);
        };

        const resetAll = () => {
            activeKind = "all";
            if (searchInput) {
                searchInput.value = "";
                searchInput.focus();
            }
            syncPills();
            applyFilter(true);
        };

        try {
            const params = new URLSearchParams(window.location.search);
            const initQ = (params.get("q") || "").trim();
            const initKind = (params.get("kind") || "").trim().toLowerCase();
            if (initQ && searchInput) searchInput.value = initQ;
            if (initKind && validKinds.has(initKind)) activeKind = initKind;
        } catch (_) {
            // Ignore URL errors.
        }
        syncPills();

        if (searchInput) {
            searchInput.addEventListener("input", () => applyFilter(true));
            searchInput.addEventListener("keydown", (e) => {
                if (e.key === "Escape" && searchInput.value) {
                    e.preventDefault();
                    searchInput.value = "";
                    applyFilter(true);
                }
            });
        }
        if (searchClear) {
            searchClear.addEventListener("click", () => {
                if (searchInput) {
                    searchInput.value = "";
                    searchInput.focus();
                }
                applyFilter(true);
            });
        }
        pills.forEach(p => {
            p.addEventListener("click", () => {
                activeKind = p.getAttribute("data-tag-filter") || "all";
                syncPills();
                applyFilter(true);
            });
        });
        if (resetBtn) resetBtn.addEventListener("click", resetAll);
        if (emptyResetBtn) emptyResetBtn.addEventListener("click", resetAll);
        applyFilter(false);
    }

    // Native <dialog> Video & Playlist Theatre Modal (privacy-enhanced youtube-nocookie.com).
    // Follows Modern Web Guidance: closedby="any" + Safari pointer fallback, CSS scroll containment,
    // and iframe teardown on close so audio stops immediately on Esc or backdrop dismiss.
    function ensureVideoTheatreModal() {
        let dialog = document.getElementById("nb-yt-theatre");
        if (dialog) return dialog;
        dialog = document.createElement("dialog");
        dialog.id = "nb-yt-theatre";
        dialog.className = "nb-yt-theatre";
        dialog.setAttribute("closedby", "any");
        dialog.setAttribute("aria-labelledby", "nb-yt-theatre-title");
        dialog.innerHTML = `
            <div class="nb-yt-theatre__header">
                <h2 id="nb-yt-theatre-title" class="nb-yt-theatre__title">Video Player</h2>
                <div class="nb-yt-theatre__controls">
                    <a class="nb-bp-lb-btn nb-yt-theatre__hub" href="#" hidden>📂 Video Hub</a>
                    <a class="nb-bp-lb-btn nb-yt-theatre__ext" href="#" target="_blank" rel="noopener noreferrer">YouTube ↗</a>
                    <button type="button" class="nb-bp-lb-btn nb-yt-theatre__close" aria-label="Close video player">&times;</button>
                </div>
            </div>
            <div class="nb-yt-theatre__stage"></div>
        `;
        document.body.appendChild(dialog);

        const titleEl = dialog.querySelector("#nb-yt-theatre-title");
        const hubEl = dialog.querySelector(".nb-yt-theatre__hub");
        const extEl = dialog.querySelector(".nb-yt-theatre__ext");
        const closeBtn = dialog.querySelector(".nb-yt-theatre__close");
        const stageEl = dialog.querySelector(".nb-yt-theatre__stage");
        let openedAt = 0;

        dialog.addEventListener("close", () => {
            if (stageEl) stageEl.replaceChildren();
        });

        if (closeBtn) {
            closeBtn.addEventListener("click", () => {
                // Guard against synthetic Enter key click bounce immediately after showModal().
                if (Date.now() - openedAt < 120) return;
                if (typeof dialog.close === "function") dialog.close();
                else dialog.open = false;
            });
        }

        if (hubEl) {
            hubEl.addEventListener("click", () => {
                if (typeof dialog.close === "function") dialog.close();
            });
        }

        dialog.__openVideo = (opts) => {
            if (!opts || !opts.embedUrl) return;
            openedAt = Date.now();
            const normUrl = String(opts.embedUrl).replace("https://www.youtube.com/embed/", "https://www.youtube-nocookie.com/embed/");
            const sep = normUrl.includes("?") ? "&" : "?";
            const src = normUrl.includes("autoplay=") ? normUrl : `${normUrl}${sep}autoplay=1&rel=0`;
            dialog.classList.toggle("nb-yt-theatre--short", Boolean(opts.isShort));
            if (titleEl) titleEl.textContent = opts.title || "YouTube Video";
            if (extEl) extEl.setAttribute("href", opts.rawUrl || normUrl);
            if (hubEl) {
                if (opts.hubUrl) {
                    hubEl.setAttribute("href", opts.hubUrl);
                    hubEl.hidden = false;
                } else {
                    hubEl.hidden = true;
                }
            }
            if (stageEl) {
                const iframe = document.createElement("iframe");
                iframe.setAttribute("src", src);
                iframe.setAttribute("title", opts.title || "YouTube Video");
                iframe.setAttribute("frameborder", "0");
                iframe.setAttribute("allow", "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share");
                iframe.setAttribute("allowfullscreen", "true");
                iframe.className = "nb-yt-theatre__iframe";
                stageEl.replaceChildren(iframe);
            }
            if (typeof dialog.showModal === "function") {
                dialog.showModal();
            } else {
                dialog.open = true;
            }
            if (closeBtn) {
                setTimeout(() => {
                    if (dialog.open && typeof closeBtn.focus === "function") {
                        closeBtn.focus();
                    }
                }, 0);
            }
        };

        if (typeof HTMLDialogElement !== "undefined" && !("closedBy" in HTMLDialogElement.prototype)) {
            let pressedOutside = false;
            const isOutside = (e) => {
                const r = dialog.getBoundingClientRect();
                return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
            };
            dialog.addEventListener("pointerdown", (e) => { pressedOutside = isOutside(e); });
            dialog.addEventListener("pointerup", (e) => {
                if (pressedOutside && isOutside(e) && typeof dialog.close === "function") dialog.close();
                pressedOutside = false;
            });
        }

        return dialog;
    }

    function bindVideoTheatreOnce() {
        if (window.__nbYtTheatreBound) return;
        window.__nbYtTheatreBound = true;
        document.addEventListener("click", (e) => {
            if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
            const target = e.target && e.target.closest ? e.target : null;
            if (!target) return;

            // 1. Inline ▶ Watch buttons (category pages + /videos/ table ▶ Play buttons)
            const watchBtn = target.closest(".v2-inline-watch");
            if (watchBtn) {
                const embedUrl = watchBtn.getAttribute("data-yt-embed") || "";
                if (!embedUrl) return;
                e.preventDefault();
                const dialog = ensureVideoTheatreModal();
                dialog.__openVideo({
                    embedUrl,
                    rawUrl: watchBtn.getAttribute("data-yt-raw") || embedUrl,
                    title: watchBtn.getAttribute("data-yt-title") || "YouTube Video",
                    isShort: watchBtn.getAttribute("data-yt-short") === "1",
                    hubUrl: ""
                });
                return;
            }

            // 2. Homepage Quick-Hit Shorts (9:16 vertical theatre)
            const shortLink = target.closest(".video-short-card__media, .video-short-card__title a");
            if (shortLink) {
                const href = shortLink.getAttribute("href") || "";
                const sm = href.match(/\/shorts\/([^?&#/]+)/);
                if (!sm) return;
                e.preventDefault();
                const card = shortLink.closest(".video-short-card");
                const titleEl = card ? card.querySelector(".video-short-card__title") : null;
                const dialog = ensureVideoTheatreModal();
                dialog.__openVideo({
                    embedUrl: `https://www.youtube-nocookie.com/embed/${sm[1]}`,
                    rawUrl: href,
                    title: titleEl ? (titleEl.textContent || "").trim() : "YouTube Short",
                    isShort: true,
                    hubUrl: "/videos/"
                });
                return;
            }

            // 3. Homepage Podcast cards & playlist links (16:9 theatre)
            const podLink = target.closest(".video-media-card--podcast .video-media-card__media, .video-media-card--podcast .video-media-card__title a, .video-media-tabs__action--podcasts");
            if (podLink) {
                const href = podLink.getAttribute("href") || "";
                const vm = href.match(/[?&]v=([^&#]+)/);
                const lm = href.match(/[?&]list=([^&#]+)/);
                if (!vm && !lm) return;
                e.preventDefault();
                const card = podLink.closest(".video-media-card");
                const titleEl = card ? card.querySelector(".video-media-card__title") : null;
                const embedUrl = vm
                    ? `https://www.youtube-nocookie.com/embed/${vm[1]}${lm ? `?list=${lm[1]}` : ""}`
                    : `https://www.youtube-nocookie.com/embed/videoseries?list=${lm[1]}`;
                const dialog = ensureVideoTheatreModal();
                dialog.__openVideo({
                    embedUrl,
                    rawUrl: href,
                    title: titleEl ? (titleEl.textContent || "").trim() : (podLink.textContent || "Nubenetes Podcast").trim(),
                    isShort: false,
                    hubUrl: "/videos/"
                });
                return;
            }

            // 4. Category Intelligence Bar companion playlist links
            const _aLink = target.closest("a");
            const intelLink = (_aLink && _aLink.closest(".v2-cat-intel__media")) ? _aLink : null;
            if (intelLink) {
                const href = intelLink.getAttribute("href") || "";
                const lm = href.includes("youtube.com/playlist") ? href.match(/[?&]list=([^&#]+)/) : null;
                if (!lm) return;
                e.preventDefault();
                const dialog = ensureVideoTheatreModal();
                dialog.__openVideo({
                    embedUrl: `https://www.youtube-nocookie.com/embed/videoseries?list=${lm[1]}`,
                    rawUrl: href,
                    title: (intelLink.textContent || "Companion Playlist").trim(),
                    isShort: false,
                    hubUrl: `/videos/`
                });
            }
        });
    }

    // Deep-link support for #video-<id> and #playlist-<id>: auto-expand the collapsed ??? note card
    // and scroll it smoothly into view so Video Spotlight links open ready to play.
    function openTargetVideoFromHash() {
        const hash = window.location.hash || "";
        if (!hash.startsWith("#video-") && !hash.startsWith("#playlist-")) return;
        const anchorId = decodeURIComponent(hash.slice(1));
        const anchor = document.getElementById(anchorId);
        if (!anchor) return;

        const filterContainer = document.querySelector(".v2-filter-container");
        if (filterContainer && typeof filterContainer.__exitCardsView === "function") {
            filterContainer.__exitCardsView();
        }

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

    // Unified self-maintaining right-sidebar TOC (#nb-page-toc) for all non-/blueprints/ V2 pages.
    // Built deterministically from the rendered DOM so every automated workflow (04.1, 03.3, 07.1, 09)
    // automatically inherits the collapsible 2-level design, live filter counts, and scrollspy.
    function initUniversalRightSidebarToc() {
        if (window.__nbPageTocObserver) {
            try { window.__nbPageTocObserver.disconnect(); } catch (_) {}
            window.__nbPageTocObserver = null;
        }
        if (window.__nbPageTocScrollEnd && typeof document.removeEventListener === "function") {
            document.removeEventListener("scrollend", window.__nbPageTocScrollEnd);
            window.__nbPageTocScrollEnd = null;
        }
        window.__nbSyncPageToc = null;

        const stalePageToc = document.getElementById("nb-page-toc");
        if (stalePageToc) stalePageToc.remove();

        // /blueprints/ owns #nb-bp-toc and .nb-bp-sidebar-active.
        if (document.querySelector(".nb-bp-gallery")) {
            document.querySelectorAll(".nb-native-toc-suppressed").forEach(el => {
                el.classList.remove("nb-native-toc-suppressed");
            });
            return;
        }

        const contentArea = document.querySelector(".md-content__inner");
        const secSidebar = document.querySelector(".md-sidebar--secondary");
        if (!contentArea || !secSidebar) return;

        const secNav = secSidebar.querySelector(".md-nav--secondary") || secSidebar;
        Array.from(secNav.children || []).forEach(ch => {
            if (ch && ch.classList) ch.classList.remove("nb-native-toc-suppressed");
        });

        const BLOCKED_ANCESTORS = new Set(["ARTICLE", "DIALOG", "DETAILS", "ASIDE", "NAV"]);
        const BLOCKED_HEADING_CLASSES = [
            "nb-bp-card__title",
            "nb-vid-card-chapter",
            "nb-vid-card__title",
            "nb-vid-dim-card__title",
            "nb-premise-lane__title",
            "v2-pick-card__title"
        ];

        const isContentSectionHeading = (el) => {
            if (!el || (el.tagName !== "H2" && el.tagName !== "H3")) return false;
            if (el.classList && BLOCKED_HEADING_CLASSES.some(cls => el.classList.contains(cls))) {
                return false;
            }
            let cur = el.parentElement;
            while (cur && cur !== contentArea) {
                if (BLOCKED_ANCESTORS.has(cur.tagName)) return false;
                if (cur.classList && (
                    cur.classList.contains("v2-video-cards-wrap") ||
                    cur.classList.contains("v2-flat-results-wrap") ||
                    cur.classList.contains("admonition")
                )) {
                    return false;
                }
                cur = cur.parentElement;
            }
            return true;
        };

        const extractRawHeadingText = (el) => {
            const clone = el.cloneNode(true);
            if (clone.querySelectorAll) {
                clone.querySelectorAll(".headerlink").forEach(a => a.remove());
                clone.querySelectorAll(".nb-bp-track-count").forEach(s => s.remove());
            }
            return (clone.textContent || "").replace(/\s+/g, " ").trim();
        };

        const cleanTocDisplayLabel = (rawText, isBlueprintZone) => {
            let label = String(rawText || "").replace(/\s+\(\d+\)$/, "").trim();
            if (isBlueprintZone) {
                if (label.startsWith("Architectural Blueprint: ")) {
                    label = "📐 " + label.slice("Architectural Blueprint: ".length);
                } else if (label.startsWith("Foundations Blueprint: ")) {
                    label = "📐 " + label.slice("Foundations Blueprint: ".length);
                } else if (label.startsWith("Career and Architecture Blueprint: ")) {
                    label = "📐 " + label.slice("Career and Architecture Blueprint: ".length);
                }
            }
            return label || rawText;
        };

        const slugifyHeading = (text) => {
            const s = String(text || "")
                .toLowerCase()
                .replace(/&/g, " and ")
                .replace(/[^a-z0-9\s-]/g, "")
                .trim()
                .replace(/\s+/g, "-");
            return s || "section";
        };

        const usedIds = new Set();
        const ensureHeadingId = (el, rawText, preferredSlug) => {
            let id = el.id || "";
            if (!id) {
                const base = slugifyHeading(preferredSlug || rawText);
                id = base;
                let n = 2;
                while (usedIds.has(id)) {
                    id = `${base}-${n++}`;
                }
                el.id = id;
            }
            usedIds.add(id);
            if (el.getAttribute("tabindex") === null) {
                el.setAttribute("tabindex", "-1");
            }
            return id;
        };

        const getDocumentOrderList = (root) => {
            const out = [];
            const walk = (node) => {
                const kids = node.children || [];
                for (let i = 0; i < kids.length; i++) {
                    const ch = kids[i];
                    out.push(ch);
                    walk(ch);
                }
            };
            walk(root);
            return out;
        };

        const docNodes = getDocumentOrderList(contentArea);
        const nodeIndexMap = new Map();
        docNodes.forEach((el, idx) => nodeIndexMap.set(el, idx));

        const collectRangeElements = (startEl, stopElsSet, predicate) => {
            const startIdx = nodeIndexMap.get(startEl);
            if (startIdx === undefined) return [];
            const found = [];
            for (let i = startIdx + 1; i < docNodes.length; i++) {
                const cur = docNodes[i];
                if (stopElsSet.has(cur)) break;
                if (predicate(cur)) found.push(cur);
            }
            return found;
        };

        const countVisible = (els) => {
            let cnt = 0;
            for (let i = 0; i < els.length; i++) {
                if (!els[i].classList.contains("v2-filtered-hidden")) cnt++;
            }
            return cnt;
        };

        const isInsideHiddenWrap = (el) => {
            if (!el) return false;
            if (el.classList && el.classList.contains("v2-filtered-hidden")) return true;
            if (typeof el.closest === "function") {
                const tagSec = el.closest(".v2-tag-section");
                if (tagSec && tagSec.classList.contains("v2-filtered-hidden")) return true;
                const tmSec = el.closest(".topic-map-dim");
                if (tmSec && tmSec.classList.contains("v2-filtered-hidden")) return true;
            }
            return false;
        };

        const allContentHeadings = docNodes.filter(isContentSectionHeading);
        const isTagsPage = Boolean(contentArea.querySelector(".nb-tags-controls") && contentArea.querySelectorAll(".v2-tag-section").length > 0);
        const isTopicMapPage = Boolean(contentArea.querySelector(".nb-tm-controls") && contentArea.querySelectorAll(".topic-map-dim").length > 0);
        const isDigestPage = Boolean(contentArea.querySelector(".nb-digest-controls"));
        const isVideoHubPage = Boolean(contentArea.querySelector(".nb-vidhub-controls"));

        let descriptor = null;

        if (isTagsPage) {
            const tagSections = Array.from(contentArea.querySelectorAll(".v2-tag-section"));
            const heatTags = Array.from(contentArea.querySelectorAll(".v2-heat-tag"));
            const heatCountMap = new Map();
            heatTags.forEach(a => {
                const slug = a.getAttribute("data-tag-slug") || (a.getAttribute("href") || "").replace(/^#/, "");
                const nEl = a.querySelector(".v2-heat-n");
                if (slug && nEl) {
                    const n = parseInt((nEl.textContent || "").trim(), 10);
                    if (Number.isFinite(n)) heatCountMap.set(slug, n);
                }
            });

            const kindDefs = [
                { kind: "maturity", label: "Maturity & Quality", openByDefault: true },
                { kind: "domain", label: "Technical Domains", openByDefault: false },
                { kind: "language", label: "Languages", openByDefault: false }
            ];
            const kindBuckets = new Map();
            kindDefs.forEach(kd => kindBuckets.set(kd.kind, []));
            tagSections.forEach(sec => {
                const k = sec.getAttribute("data-tag-kind") || "domain";
                if (!kindBuckets.has(k)) kindBuckets.set(k, []);
                kindBuckets.get(k).push(sec);
            });

            const groups = [];
            let gIdx = 1;
            const firstHeatH2 = allContentHeadings.find(h => h.tagName === "H2" && extractRawHeadingText(h).toLowerCase().includes("heatmap"));
            if (firstHeatH2) {
                const raw = extractRawHeadingText(firstHeatH2);
                const id = ensureHeadingId(firstHeatH2, raw);
                groups.push({
                    id,
                    num: String(gIdx++),
                    label: cleanTocDisplayLabel(raw, false),
                    fullTitle: raw,
                    targetEl: firstHeatH2,
                    openByDefault: false,
                    scrollable: false,
                    isDynamicCount: true,
                    getCount: () => countVisible(heatTags),
                    onNavigate: null,
                    children: []
                });
            }

            let anyOpenAssigned = false;
            kindDefs.forEach(kd => {
                const secs = kindBuckets.get(kd.kind) || [];
                if (secs.length === 0) return;
                const firstH2 = secs[0].querySelector("h2") || secs[0];
                const firstId = ensureHeadingId(firstH2, extractRawHeadingText(firstH2), secs[0].getAttribute("data-tag-slug") || kd.kind);
                const children = secs.map(sec => {
                    const slug = sec.getAttribute("data-tag-slug") || "";
                    const h2 = sec.querySelector("h2") || sec;
                    const raw = extractRawHeadingText(h2) || sec.getAttribute("data-tag-name") || slug;
                    const id = ensureHeadingId(h2, raw, slug);
                    let resCount = heatCountMap.has(slug) ? heatCountMap.get(slug) : null;
                    if (resCount === null) {
                        const sum = sec.querySelector("summary");
                        const m = sum ? (sum.textContent || "").match(/of\s+(\d+)\s+resources/i) : null;
                        resCount = m ? parseInt(m[1], 10) : sec.querySelectorAll("li").length;
                    }
                    return {
                        id,
                        label: cleanTocDisplayLabel(raw, false),
                        fullTitle: raw,
                        targetEl: h2,
                        isDynamicCount: true,
                        getCount: () => (sec.classList.contains("v2-filtered-hidden") ? 0 : resCount),
                        onNavigate: () => {
                            const det = sec.querySelector("details");
                            if (det) det.open = true;
                        }
                    };
                });
                const shouldOpen = kd.openByDefault || (!anyOpenAssigned && groups.every(g => g.children.length === 0));
                if (shouldOpen) anyOpenAssigned = true;
                groups.push({
                    id: `tag-group-${kd.kind}`,
                    hrefId: firstId,
                    num: String(gIdx++),
                    label: kd.label,
                    fullTitle: kd.label,
                    targetEl: firstH2,
                    openByDefault: shouldOpen,
                    scrollable: secs.length > 25,
                    isDynamicCount: true,
                    getCount: () => countVisible(secs),
                    onNavigate: null,
                    children
                });
            });

            descriptor = {
                headingText: "Tags Index",
                getResetBtn: () => contentArea.querySelector("#nb-tags-reset"),
                getTotalCount: () => countVisible(tagSections),
                zones: [{ label: "", getZoneCount: null, groups }]
            };
        } else if (isTopicMapPage) {
            const heatCells = Array.from(contentArea.querySelectorAll(".topic-heatcell"));
            const dirSections = Array.from(contentArea.querySelectorAll(".topic-map-dim"));
            const allDirLis = [];
            dirSections.forEach(sec => allDirLis.push(...Array.from(sec.querySelectorAll("li"))));

            const heatH2 = allContentHeadings.find(h => h.tagName === "H2" && extractRawHeadingText(h).toLowerCase().includes("heatmap"));
            const dirH2 = allContentHeadings.find(h => h.tagName === "H2" && extractRawHeadingText(h).toLowerCase().includes("directory"));
            const groups = [];
            let gIdx = 1;
            if (heatH2) {
                const raw = extractRawHeadingText(heatH2);
                const id = ensureHeadingId(heatH2, raw);
                groups.push({
                    id,
                    num: String(gIdx++),
                    label: cleanTocDisplayLabel(raw, false),
                    fullTitle: raw,
                    targetEl: heatH2,
                    openByDefault: false,
                    scrollable: false,
                    isDynamicCount: true,
                    getCount: () => countVisible(heatCells),
                    onNavigate: null,
                    children: []
                });
            }

            const firstDirH2 = dirH2 || (dirSections[0] ? (dirSections[0].querySelector("h2") || dirSections[0]) : null);
            if (firstDirH2) {
                const dirRaw = dirH2 ? extractRawHeadingText(dirH2) : "Full Category Directory";
                const dirId = ensureHeadingId(firstDirH2, dirRaw);
                const children = dirSections.map(sec => {
                    const h2 = sec.querySelector("h2") || sec;
                    const raw = extractRawHeadingText(h2) || sec.getAttribute("data-dim") || "Dimension";
                    const id = ensureHeadingId(h2, raw);
                    const lis = Array.from(sec.querySelectorAll("li"));
                    return {
                        id,
                        label: cleanTocDisplayLabel(raw, false),
                        fullTitle: raw,
                        targetEl: h2,
                        isDynamicCount: true,
                        getCount: () => countVisible(lis),
                        onNavigate: null
                    };
                });
                groups.push({
                    id: dirId,
                    num: String(gIdx++),
                    label: cleanTocDisplayLabel(dirRaw, false),
                    fullTitle: dirRaw,
                    targetEl: firstDirH2,
                    openByDefault: true,
                    scrollable: false,
                    isDynamicCount: true,
                    getCount: () => countVisible(allDirLis),
                    onNavigate: null,
                    children
                });
            }

            descriptor = {
                headingText: "Topic Directory",
                getResetBtn: () => contentArea.querySelector("#nb-tm-reset"),
                getTotalCount: () => countVisible(allDirLis),
                zones: [{ label: "", getZoneCount: null, groups }]
            };
        } else if (isDigestPage) {
            const h2s = allContentHeadings.filter(h => h.tagName === "H2");
            const h2StopSet = new Set(h2s);
            const allRowsSet = new Set();
            const groups = h2s.map((h2, idx) => {
                const raw = extractRawHeadingText(h2);
                const id = ensureHeadingId(h2, raw);
                const rows = collectRangeElements(h2, h2StopSet, el => el.tagName === "TR" && !el.querySelector("th"));
                rows.forEach(r => allRowsSet.add(r));
                return {
                    id,
                    num: String(idx + 1),
                    label: cleanTocDisplayLabel(raw, false),
                    fullTitle: raw,
                    targetEl: h2,
                    openByDefault: false,
                    scrollable: false,
                    isDynamicCount: rows.length > 0,
                    getCount: rows.length > 0 ? () => countVisible(rows) : null,
                    onNavigate: null,
                    children: []
                };
            });
            const allRows = Array.from(allRowsSet);

            descriptor = {
                headingText: "Digest Domains",
                getResetBtn: () => contentArea.querySelector("#nb-digest-reset"),
                getTotalCount: () => (allRows.length > 0 ? countVisible(allRows) : groups.length),
                zones: [{ label: "", getZoneCount: null, groups }]
            };
        } else if (isVideoHubPage) {
            const h2StopSet = new Set(allContentHeadings.filter(h => h.tagName === "H2"));
            const anyHeadingStopSet = new Set(allContentHeadings);
            const allCatalogRowsSet = new Set();
            const groups = [];
            let curGroup = null;
            let gIdx = 1;
            let firstOpenAssigned = false;

            const buildVideoHubRangeCounter = (headingEl, stopSet, collectGlobal) => {
                const rows = collectRangeElements(headingEl, stopSet, el => el.tagName === "TR" && !el.querySelector("th"));
                if (rows.length > 0) {
                    if (collectGlobal) rows.forEach(r => allCatalogRowsSet.add(r));
                    return { isDynamicCount: true, getCount: () => countVisible(rows) };
                }
                const dimCards = collectRangeElements(headingEl, stopSet, el => el.classList && el.classList.contains("nb-vid-dim-card"));
                if (dimCards.length > 0) {
                    const n = dimCards.length;
                    return { isDynamicCount: false, getCount: () => n };
                }
                const drawers = collectRangeElements(headingEl, stopSet, el => el.tagName === "DETAILS" && el.classList.contains("video-recent-details"));
                if (drawers.length > 0) {
                    const n = drawers.length;
                    return { isDynamicCount: false, getCount: () => n };
                }
                return { isDynamicCount: false, getCount: null };
            };

            allContentHeadings.forEach(h => {
                const raw = extractRawHeadingText(h);
                const id = ensureHeadingId(h, raw);
                if (h.tagName === "H2" || !curGroup) {
                    const counter = buildVideoHubRangeCounter(h, h2StopSet, true);
                    curGroup = {
                        id,
                        num: String(gIdx++),
                        label: cleanTocDisplayLabel(raw, false),
                        fullTitle: raw,
                        targetEl: h,
                        openByDefault: false,
                        scrollable: false,
                        isDynamicCount: counter.isDynamicCount,
                        getCount: counter.getCount,
                        onNavigate: null,
                        children: []
                    };
                    groups.push(curGroup);
                } else {
                    const counter = buildVideoHubRangeCounter(h, anyHeadingStopSet, false);
                    curGroup.children.push({
                        id,
                        label: cleanTocDisplayLabel(raw, false),
                        fullTitle: raw,
                        targetEl: h,
                        isDynamicCount: counter.isDynamicCount,
                        getCount: counter.getCount,
                        onNavigate: null
                    });
                    if (!firstOpenAssigned) {
                        curGroup.openByDefault = true;
                        firstOpenAssigned = true;
                    }
                }
            });

            const allCatalogRows = Array.from(allCatalogRowsSet);
            descriptor = {
                headingText: "Video Hub",
                getResetBtn: () => contentArea.querySelector("#nb-vidhub-reset"),
                getTotalCount: () => (allCatalogRows.length > 0 ? countVisible(allCatalogRows) : groups.length),
                zones: [{ label: "", getZoneCount: null, groups }]
            };
        } else {
            // Mode 5: Curation Hubs, Video Learning Dimensions, Homepage /, /methodology/, etc.
            if (allContentHeadings.length === 0) {
                secSidebar.classList.remove("nb-bp-sidebar-active");
                return;
            }
            const resourcesStart = contentArea.querySelector(".v2-resources-start");
            const filterContainer = contentArea.querySelector(".v2-filter-container");
            const pathname = (window.location && window.location.pathname) ? window.location.pathname : "";
            const isVideoDimPage = Boolean(
                filterContainer &&
                contentArea.querySelector("details.note") &&
                (pathname.includes("/videos/") || contentArea.querySelectorAll("ul > li").length === 0)
            );
            const h1El = contentArea.querySelector("h1");
            const h1Text = h1El ? (h1El.textContent || "") : "";
            const headingText = isVideoDimPage
                ? "Video Chapters"
                : (h1Text.includes("Nubenetes Elite Portal (V2)") ? "Portal Overview" : "On This Page");

            const boundaryIdx = resourcesStart ? nodeIndexMap.get(resourcesStart) : undefined;
            const preHeadings = [];
            const postHeadings = [];
            allContentHeadings.forEach(h => {
                const hIdx = nodeIndexMap.get(h);
                if (boundaryIdx !== undefined && hIdx !== undefined && hIdx < boundaryIdx) {
                    preHeadings.push(h);
                } else {
                    postHeadings.push(h);
                }
            });

            const preH2Stop = new Set(preHeadings.filter(h => h.tagName === "H2"));
            if (resourcesStart) preH2Stop.add(resourcesStart);

            const preGroups = [];
            let curPre = null;
            preHeadings.forEach(h => {
                const raw = extractRawHeadingText(h);
                const id = ensureHeadingId(h, raw);
                if (h.tagName === "H2" || !curPre) {
                    const pickCards = collectRangeElements(h, preH2Stop, el => el.classList && el.classList.contains("v2-pick-card"));
                    curPre = {
                        id,
                        num: "",
                        label: cleanTocDisplayLabel(raw, true),
                        fullTitle: raw,
                        targetEl: h,
                        openByDefault: false,
                        scrollable: false,
                        isDynamicCount: false,
                        getCount: pickCards.length > 0 ? () => pickCards.length : null,
                        onNavigate: null,
                        children: []
                    };
                    preGroups.push(curPre);
                } else {
                    curPre.children.push({
                        id,
                        label: cleanTocDisplayLabel(raw, true),
                        fullTitle: raw,
                        targetEl: h,
                        isDynamicCount: false,
                        getCount: null,
                        onNavigate: null
                    });
                }
            });
            preGroups.forEach(g => {
                if (!g.getCount && g.children.length > 0) {
                    const childCount = g.children.length;
                    g.getCount = () => childCount;
                }
            });

            const isFilterableItem = (el) => {
                if (isVideoDimPage) {
                    return el.tagName === "DETAILS" && el.classList.contains("note");
                }
                if (el.tagName !== "LI") return false;
                if (!el.querySelector || !el.querySelector("a[href]")) return false;
                if (typeof el.closest === "function" && (
                    el.closest(".v2-filter-container") ||
                    el.closest(".v2-top-picks") ||
                    el.closest(".v2-flat-results-wrap")
                )) {
                    return false;
                }
                return true;
            };

            const postH2Stop = new Set(postHeadings.filter(h => h.tagName === "H2"));
            const postAnyStop = new Set(postHeadings);
            const allPostItemsSet = new Set();
            const postGroups = [];
            let curPost = null;
            let firstPostOpenAssigned = false;

            postHeadings.forEach(h => {
                const raw = extractRawHeadingText(h);
                const id = ensureHeadingId(h, raw);
                if (h.tagName === "H2" || !curPost) {
                    let grpCounter = { isDynamicCount: false, getCount: null };
                    if (filterContainer) {
                        const items = collectRangeElements(h, postH2Stop, isFilterableItem);
                        items.forEach(it => allPostItemsSet.add(it));
                        if (items.length > 0) {
                            grpCounter = { isDynamicCount: true, getCount: () => countVisible(items) };
                        }
                    }
                    curPost = {
                        id,
                        num: "",
                        label: cleanTocDisplayLabel(raw, false),
                        fullTitle: raw,
                        targetEl: h,
                        openByDefault: false,
                        scrollable: false,
                        isDynamicCount: grpCounter.isDynamicCount,
                        getCount: grpCounter.getCount,
                        onNavigate: null,
                        children: []
                    };
                    postGroups.push(curPost);
                } else {
                    let childCounter = { isDynamicCount: false, getCount: null };
                    if (filterContainer) {
                        const items = collectRangeElements(h, postAnyStop, isFilterableItem);
                        items.forEach(it => allPostItemsSet.add(it));
                        if (items.length > 0) {
                            childCounter = { isDynamicCount: true, getCount: () => countVisible(items) };
                        }
                    }
                    curPost.children.push({
                        id,
                        label: cleanTocDisplayLabel(raw, false),
                        fullTitle: raw,
                        targetEl: h,
                        isDynamicCount: childCounter.isDynamicCount,
                        getCount: childCounter.getCount,
                        onNavigate: null
                    });
                    if (!firstPostOpenAssigned) {
                        curPost.openByDefault = true;
                        firstPostOpenAssigned = true;
                    }
                }
            });

            if (!filterContainer) {
                postGroups.forEach(g => {
                    if (!g.getCount && g.children.length > 0) {
                        const childCount = g.children.length;
                        g.getCount = () => childCount;
                    }
                });
            }

            const allPostItems = filterContainer ? Array.from(allPostItemsSet) : [];
            const fallbackPostItems = (filterContainer && allPostItems.length === 0)
                ? collectRangeElements(filterContainer, new Set(), isFilterableItem)
                : [];
            const totalPostPool = allPostItems.length > 0 ? allPostItems : fallbackPostItems;

            const shouldSplitZones = (
                preGroups.length > 0 &&
                postGroups.length > 0 &&
                (preGroups.length > 1 || !preGroups[0].label.toLowerCase().includes("essential picks"))
            );

            let zones;
            if (shouldSplitZones) {
                postGroups.forEach((g, idx) => { g.num = String(idx + 1); });
                zones = [
                    {
                        label: "Architecture & Overview",
                        isDynamicCount: false,
                        getZoneCount: () => preGroups.length,
                        groups: preGroups
                    },
                    {
                        label: "Curated Resources",
                        isDynamicCount: Boolean(filterContainer),
                        getZoneCount: filterContainer ? () => countVisible(totalPostPool) : () => postGroups.length,
                        groups: postGroups
                    }
                ];
            } else {
                const combined = preGroups.concat(postGroups);
                combined.forEach((g, idx) => { g.num = String(idx + 1); });
                zones = [{ label: "", isDynamicCount: false, getZoneCount: null, groups: combined }];
            }

            descriptor = {
                headingText,
                getResetBtn: () => filterContainer ? filterContainer.querySelector(".v2-reset-btn") : null,
                getTotalCount: () => filterContainer
                    ? countVisible(totalPostPool)
                    : zones.reduce((acc, z) => acc + z.groups.length, 0),
                zones
            };
        }

        const totalGroupsCount = descriptor.zones.reduce((acc, z) => acc + z.groups.length, 0);
        if (totalGroupsCount === 0) {
            secSidebar.classList.remove("nb-bp-sidebar-active");
            return;
        }

        const collapsibleGroups = [];
        descriptor.zones.forEach(z => {
            z.groups.forEach(g => {
                if (g.children && g.children.length > 0) collapsibleGroups.push(g);
            });
        });
        const hasAnyCollapsible = collapsibleGroups.length > 0;

        // Build #nb-page-toc using the exact .nb-bp-toc visual language from /blueprints/.
        const tocEl = document.createElement("div");
        tocEl.id = "nb-page-toc";
        tocEl.className = "nb-bp-toc";

        const headerEl = document.createElement("div");
        headerEl.className = "nb-bp-toc__header";

        const headingSpan = document.createElement("span");
        headingSpan.className = "nb-bp-toc__heading";
        headingSpan.appendChild(document.createTextNode(descriptor.headingText + " "));
        const totalBadge = document.createElement("span");
        totalBadge.id = "nb-page-toc-total";
        totalBadge.className = "nb-bp-toc__total";
        totalBadge.textContent = String(descriptor.getTotalCount());
        headingSpan.appendChild(totalBadge);
        headerEl.appendChild(headingSpan);

        const toolsEl = document.createElement("div");
        toolsEl.className = "nb-bp-toc__tools";

        const resetToolBtn = document.createElement("button");
        resetToolBtn.type = "button";
        resetToolBtn.id = "nb-page-toc-reset";
        resetToolBtn.className = "nb-bp-toc__tool-btn nb-bp-toc__tool-btn--reset";
        resetToolBtn.textContent = "Reset";
        resetToolBtn.hidden = true;
        toolsEl.appendChild(resetToolBtn);

        let expandToolBtn = null;
        if (hasAnyCollapsible) {
            expandToolBtn = document.createElement("button");
            expandToolBtn.type = "button";
            expandToolBtn.id = "nb-page-toc-expand";
            expandToolBtn.className = "nb-bp-toc__tool-btn";
            expandToolBtn.textContent = "Expand all";
            expandToolBtn.setAttribute("aria-expanded", "false");
            toolsEl.appendChild(expandToolBtn);
        }
        headerEl.appendChild(toolsEl);
        tocEl.appendChild(headerEl);

        const tracksWrap = document.createElement("div");
        tracksWrap.className = "nb-bp-toc__tracks";
        tracksWrap.setAttribute("role", "region");
        tracksWrap.setAttribute("aria-label", descriptor.headingText);

        const zoneRefs = [];
        const groupRefs = [];
        const groupRefByKey = new Map();
        const itemRefById = new Map();
        const targetEntries = [];

        descriptor.zones.forEach((zone, zIdx) => {
            if (zone.label) {
                const zLabel = document.createElement("div");
                zLabel.className = "nb-bp-toc__zone-label";
                const zText = document.createElement("span");
                zText.textContent = zone.label;
                zLabel.appendChild(zText);
                let zBadge = null;
                if (typeof zone.getZoneCount === "function") {
                    zBadge = document.createElement("span");
                    zBadge.className = "nb-bp-toc__count";
                    zBadge.textContent = String(zone.getZoneCount());
                    zLabel.appendChild(zBadge);
                }
                tracksWrap.appendChild(zLabel);
                zoneRefs.push({ zone, badgeEl: zBadge });
            }

            zone.groups.forEach((grp, gIdx) => {
                const grpKey = `${zIdx}-${gIdx}`;
                const hasChildren = Boolean(grp.children && grp.children.length > 0);
                const grpDiv = document.createElement("div");
                grpDiv.className = (hasChildren && grp.openByDefault) ? "nb-bp-toc__group is-open" : "nb-bp-toc__group";
                grpDiv.setAttribute("data-page-toc-group", grpKey);

                const rowDiv = document.createElement("div");
                rowDiv.className = "nb-bp-toc__track-row";

                let toggleBtn = null;
                if (hasChildren) {
                    toggleBtn = document.createElement("button");
                    toggleBtn.type = "button";
                    toggleBtn.className = "nb-bp-toc__toggle";
                    toggleBtn.setAttribute("data-page-toc-toggle", grpKey);
                    toggleBtn.setAttribute("aria-expanded", String(Boolean(grp.openByDefault)));
                    toggleBtn.setAttribute("aria-controls", `nb-page-toc-sub-${grpKey}`);
                    toggleBtn.setAttribute("aria-label", `Toggle ${grp.fullTitle}`);
                    toggleBtn.textContent = "▸";
                    rowDiv.appendChild(toggleBtn);
                } else if (hasAnyCollapsible) {
                    const spacer = document.createElement("span");
                    spacer.className = "nb-bp-toc__spacer";
                    spacer.setAttribute("aria-hidden", "true");
                    rowDiv.appendChild(spacer);
                }

                const hrefId = grp.hrefId || grp.id;
                const link = document.createElement("a");
                link.className = "nb-bp-toc__track-link";
                link.setAttribute("href", `#${hrefId}`);
                link.setAttribute("data-page-toc-link", hrefId);
                link.setAttribute("data-page-toc-group-key", grpKey);
                link.setAttribute("title", grp.fullTitle);

                if (grp.num) {
                    const numSpan = document.createElement("span");
                    numSpan.className = "nb-bp-toc__num";
                    numSpan.textContent = `${grp.num}.`;
                    link.appendChild(numSpan);
                }
                const lblSpan = document.createElement("span");
                lblSpan.className = "nb-bp-toc__label";
                lblSpan.textContent = grp.label;
                link.appendChild(lblSpan);

                let countBadge = null;
                if (typeof grp.getCount === "function") {
                    countBadge = document.createElement("span");
                    countBadge.className = "nb-bp-toc__count";
                    countBadge.textContent = String(grp.getCount());
                    link.appendChild(countBadge);
                }
                rowDiv.appendChild(link);
                grpDiv.appendChild(rowDiv);

                let subUl = null;
                const childRefs = [];
                if (hasChildren) {
                    subUl = document.createElement("ul");
                    subUl.id = `nb-page-toc-sub-${grpKey}`;
                    subUl.className = grp.scrollable ? "nb-bp-toc__cats nb-bp-toc__cats--scrollable" : "nb-bp-toc__cats";
                    if (!grp.openByDefault) {
                        subUl.hidden = true;
                        subUl.setAttribute("hidden", "");
                    }
                    grp.children.forEach(ch => {
                        const li = document.createElement("li");
                        li.className = "nb-bp-toc__cat-item";
                        const chLink = document.createElement("a");
                        chLink.className = "nb-bp-toc__cat-link";
                        chLink.setAttribute("href", `#${ch.id}`);
                        chLink.setAttribute("data-page-toc-link", ch.id);
                        chLink.setAttribute("data-page-toc-group-key", grpKey);
                        chLink.setAttribute("title", ch.fullTitle);

                        const chLbl = document.createElement("span");
                        chLbl.className = "nb-bp-toc__cat-label";
                        chLbl.textContent = ch.label;
                        chLink.appendChild(chLbl);

                        let chBadge = null;
                        if (typeof ch.getCount === "function") {
                            chBadge = document.createElement("span");
                            chBadge.className = "nb-bp-toc__count";
                            chBadge.textContent = String(ch.getCount());
                            chLink.appendChild(chBadge);
                        }
                        li.appendChild(chLink);
                        subUl.appendChild(li);

                        const cRef = { item: ch, link: chLink, badgeEl: chBadge, grpKey };
                        childRefs.push(cRef);
                        itemRefById.set(ch.id, cRef);
                        targetEntries.push({ id: ch.id, targetEl: ch.targetEl, link: chLink, grpKey });
                    });
                    grpDiv.appendChild(subUl);
                }

                tracksWrap.appendChild(grpDiv);
                const gRef = {
                    grpKey,
                    grp,
                    grpDiv,
                    toggleBtn,
                    subUl,
                    link,
                    badgeEl: countBadge,
                    hasChildren,
                    childRefs
                };
                groupRefs.push(gRef);
                groupRefByKey.set(grpKey, gRef);
                if (!itemRefById.has(hrefId)) {
                    itemRefById.set(hrefId, { item: grp, link, badgeEl: countBadge, grpKey });
                }
                if (grp.targetEl && !hasChildren) {
                    targetEntries.push({ id: hrefId, targetEl: grp.targetEl, link, grpKey });
                } else if (grp.targetEl && !targetEntries.some(te => te.targetEl === grp.targetEl)) {
                    targetEntries.push({ id: hrefId, targetEl: grp.targetEl, link, grpKey });
                }
            });
        });

        tocEl.appendChild(tracksWrap);

        const emptyToggleBtn = document.createElement("button");
        emptyToggleBtn.type = "button";
        emptyToggleBtn.id = "nb-page-toc-empty-toggle";
        emptyToggleBtn.className = "nb-bp-toc__empty-toggle";
        emptyToggleBtn.setAttribute("aria-pressed", "false");
        emptyToggleBtn.hidden = true;
        tocEl.appendChild(emptyToggleBtn);

        const totalTocEntries = groupRefs.reduce((n, r) => n + 1 + r.childRefs.length, 0);
        let tocSearchQuery = "";
        let showEmptyWhileFiltering = false;
        let tocFilterInput = null;
        let tocFilterClear = null;
        if (totalTocEntries >= 18) {
            const filterWrap = document.createElement("div");
            filterWrap.className = "nb-bp-toc__filter";
            tocFilterInput = document.createElement("input");
            tocFilterInput.type = "search";
            tocFilterInput.id = "nb-page-toc-filter-input";
            tocFilterInput.className = "nb-bp-toc__filter-input";
            tocFilterInput.setAttribute("placeholder", "Jump to section…");
            tocFilterInput.setAttribute("aria-label", "Jump to section");
            tocFilterInput.setAttribute("autocomplete", "off");
            tocFilterClear = document.createElement("button");
            tocFilterClear.type = "button";
            tocFilterClear.className = "nb-bp-toc__filter-clear";
            tocFilterClear.setAttribute("aria-label", "Clear section filter");
            tocFilterClear.textContent = "×";
            tocFilterClear.hidden = true;
            filterWrap.appendChild(tocFilterInput);
            filterWrap.appendChild(tocFilterClear);
            if (headerEl.nextSibling) tocEl.insertBefore(filterWrap, headerEl.nextSibling);
            else tocEl.appendChild(filterWrap);
        }

        // Hide native Material TOC items inside .md-sidebar--secondary (leaving mobile primary nav untouched).
        Array.from(secNav.children || []).forEach(ch => {
            if (ch && ch.id !== "nb-page-toc" && ch.classList) {
                ch.classList.add("nb-native-toc-suppressed");
            }
        });
        secNav.appendChild(tocEl);
        secSidebar.classList.add("nb-bp-sidebar-active");

        const collapsibleRefs = groupRefs.filter(r => r.hasChildren);
        const allLinks = Array.from(tocEl.querySelectorAll("[data-page-toc-link]"));

        const syncExpandBtn = () => {
            if (!expandToolBtn || !collapsibleRefs.length) return;
            const allOpen = collapsibleRefs.every(r => r.grpDiv.classList.contains("is-open"));
            expandToolBtn.textContent = allOpen ? "Collapse all" : "Expand all";
            expandToolBtn.setAttribute("aria-expanded", String(allOpen));
        };

        const setGroupOpen = (grpKey, open) => {
            const ref = groupRefByKey.get(grpKey);
            if (!ref || !ref.hasChildren || !ref.subUl) return;
            ref.grpDiv.classList.toggle("is-open", Boolean(open));
            if (ref.toggleBtn) ref.toggleBtn.setAttribute("aria-expanded", String(Boolean(open)));
            ref.subUl.hidden = !open;
            if (open) ref.subUl.removeAttribute("hidden");
            else ref.subUl.setAttribute("hidden", "");
            syncExpandBtn();
        };

        const setActiveLink = (activeId) => {
            let activeLinkEl = null;
            allLinks.forEach(a => {
                const isCurr = (a.getAttribute("data-page-toc-link") || "") === activeId;
                a.classList.toggle("is-current", isCurr);
                if (isCurr) {
                    a.setAttribute("aria-current", "true");
                    activeLinkEl = a;
                } else {
                    a.removeAttribute("aria-current");
                }
            });
            if (activeLinkEl) keepSidebarLinkVisible(activeLinkEl);
        };

        const applyTocSearchFilter = () => {
            const jq = (tocSearchQuery || "").trim().toLowerCase();
            if (tocFilterClear) tocFilterClear.hidden = !jq;
            groupRefs.forEach(ref => {
                if (!jq) {
                    ref.grpDiv.classList.remove("is-toc-search-hidden");
                    ref.childRefs.forEach(cRef => {
                        if (cRef.link.parentElement) cRef.link.parentElement.classList.remove("is-toc-search-hidden");
                    });
                    return;
                }
                const grpText = `${ref.grp.fullTitle} ${ref.grp.label}`.toLowerCase();
                const grpMatches = matchesSearchTokens(grpText, jq);
                let anyChildMatches = false;
                ref.childRefs.forEach(cRef => {
                    const cText = `${cRef.item.fullTitle} ${cRef.item.label}`.toLowerCase();
                    const cMatch = grpMatches || matchesSearchTokens(cText, jq);
                    if (cMatch) anyChildMatches = true;
                    if (cRef.link.parentElement) {
                        cRef.link.parentElement.classList.toggle("is-toc-search-hidden", !cMatch);
                    }
                });
                const showGrp = grpMatches || anyChildMatches;
                ref.grpDiv.classList.toggle("is-toc-search-hidden", !showGrp);
                if (anyChildMatches && !grpMatches && ref.hasChildren) {
                    setGroupOpen(ref.grpKey, true);
                }
            });
        };

        const syncPageTocState = () => {
            const rb = descriptor.getResetBtn();
            const isFilterActive = Boolean(rb && !rb.hidden);
            if (!isFilterActive) showEmptyWhileFiltering = false;
            resetToolBtn.hidden = !isFilterActive;
            if (isFilterActive) resetToolBtn.removeAttribute("hidden");
            else resetToolBtn.setAttribute("hidden", "");

            totalBadge.textContent = String(descriptor.getTotalCount());

            zoneRefs.forEach(zr => {
                if (zr.badgeEl && typeof zr.zone.getZoneCount === "function") {
                    zr.badgeEl.textContent = String(zr.zone.getZoneCount());
                }
            });

            const canCollapseGroups = isFilterActive && !tocSearchQuery && groupRefs.length > 10;
            let totalCollapsibleZeros = 0;
            const activeDynamicCollapsible = [];

            groupRefs.forEach(ref => {
                let grpCnt = null;
                if (ref.badgeEl && typeof ref.grp.getCount === "function") {
                    grpCnt = ref.grp.getCount();
                    ref.badgeEl.textContent = String(grpCnt);
                    const isZero = Boolean(ref.grp.isDynamicCount && grpCnt === 0);
                    ref.link.classList.toggle("is-zero", isZero);
                    if (ref.hasChildren && ref.grp.isDynamicCount && grpCnt > 0) {
                        activeDynamicCollapsible.push(ref.grpKey);
                    }
                }
                const isGrpZeroCollapse = Boolean(groupRefs.length > 10 && ref.grp.isDynamicCount && grpCnt === 0);
                if (isFilterActive && !tocSearchQuery && isGrpZeroCollapse) {
                    totalCollapsibleZeros++;
                }
                const grpCollapsed = Boolean(canCollapseGroups && !showEmptyWhileFiltering && isGrpZeroCollapse);
                ref.grpDiv.classList.toggle("is-filter-collapsed", grpCollapsed);

                const canCollapseChildren = isFilterActive && !tocSearchQuery && !grpCollapsed && ref.childRefs.length > 6;
                ref.childRefs.forEach(cRef => {
                    let childCnt = null;
                    if (cRef.badgeEl && typeof cRef.item.getCount === "function") {
                        childCnt = cRef.item.getCount();
                        cRef.badgeEl.textContent = String(childCnt);
                        cRef.link.classList.toggle("is-zero", Boolean(cRef.item.isDynamicCount && childCnt === 0));
                    }
                    const isChildZero = Boolean(cRef.item.isDynamicCount && childCnt === 0);
                    if (isFilterActive && !tocSearchQuery && !grpCollapsed && ref.childRefs.length > 6 && isChildZero) {
                        totalCollapsibleZeros++;
                    }
                    if (cRef.link.parentElement) {
                        cRef.link.parentElement.classList.toggle(
                            "is-filter-collapsed",
                            Boolean(canCollapseChildren && !showEmptyWhileFiltering && isChildZero)
                        );
                    }
                });
            });

            if (isFilterActive && !tocSearchQuery && totalCollapsibleZeros > 0) {
                emptyToggleBtn.hidden = false;
                emptyToggleBtn.removeAttribute("hidden");
                emptyToggleBtn.setAttribute("aria-pressed", String(showEmptyWhileFiltering));
                emptyToggleBtn.textContent = showEmptyWhileFiltering
                    ? "Hide empty sections"
                    : `+${totalCollapsibleZeros} empty ${totalCollapsibleZeros === 1 ? "section" : "sections"} hidden · Show`;
            } else {
                emptyToggleBtn.hidden = true;
                emptyToggleBtn.setAttribute("hidden", "");
                emptyToggleBtn.setAttribute("aria-pressed", "false");
            }

            if (isFilterActive && activeDynamicCollapsible.length >= 1 && activeDynamicCollapsible.length <= 3) {
                activeDynamicCollapsible.forEach(k => setGroupOpen(k, true));
            }
            applyTocSearchFilter();
            syncMobileTocCount();
        };

        if (tocFilterInput) {
            tocFilterInput.addEventListener("input", () => {
                tocSearchQuery = (tocFilterInput.value || "").trim().toLowerCase();
                syncPageTocState();
            });
            tocFilterInput.addEventListener("keydown", (ev) => {
                if (ev.key === "Escape" && tocFilterInput.value) {
                    ev.preventDefault();
                    tocFilterInput.value = "";
                    tocSearchQuery = "";
                    syncPageTocState();
                } else if (ev.key === "Enter") {
                    ev.preventDefault();
                    const firstVis = allLinks.find(a => {
                        const grpDiv = a.closest ? a.closest(".nb-bp-toc__group") : null;
                        if (grpDiv && (grpDiv.classList.contains("is-toc-search-hidden") || grpDiv.classList.contains("is-filter-collapsed"))) {
                            return false;
                        }
                        const li = a.parentElement && a.parentElement.tagName === "LI" ? a.parentElement : null;
                        if (li && (li.classList.contains("is-toc-search-hidden") || li.classList.contains("is-filter-collapsed"))) {
                            return false;
                        }
                        const subUl = li ? li.parentElement : null;
                        if (subUl && subUl.hidden) return false;
                        return true;
                    });
                    if (firstVis) firstVis.click();
                }
            });
        }
        if (tocFilterClear) {
            tocFilterClear.addEventListener("click", () => {
                if (tocFilterInput) {
                    tocFilterInput.value = "";
                    tocSearchQuery = "";
                    syncPageTocState();
                    tocFilterInput.focus();
                }
            });
        }

        tocEl.addEventListener("click", (e) => {
            const tgt = e.target;
            if (!tgt || !tgt.closest) return;

            if (tgt.closest("#nb-page-toc-empty-toggle")) {
                showEmptyWhileFiltering = !showEmptyWhileFiltering;
                syncPageTocState();
                return;
            }

            if (tgt.closest("#nb-page-toc-reset")) {
                showEmptyWhileFiltering = false;
                if (tocFilterInput) {
                    tocFilterInput.value = "";
                    tocSearchQuery = "";
                }
                const rb = descriptor.getResetBtn();
                if (rb) rb.click();
                return;
            }

            if (tgt.closest("#nb-page-toc-expand")) {
                const shouldOpen = !collapsibleRefs.every(r => r.grpDiv.classList.contains("is-open"));
                collapsibleRefs.forEach(r => setGroupOpen(r.grpKey, shouldOpen));
                return;
            }

            const toggleBtn = tgt.closest("[data-page-toc-toggle]");
            if (toggleBtn) {
                const key = toggleBtn.getAttribute("data-page-toc-toggle") || "";
                const ref = groupRefByKey.get(key);
                if (ref) setGroupOpen(key, !ref.grpDiv.classList.contains("is-open"));
                return;
            }

            const anchor = tgt.closest("[data-page-toc-link]");
            if (anchor) {
                if ((e.button !== undefined && e.button !== 0) || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) {
                    return;
                }
                e.preventDefault();
                const linkId = anchor.getAttribute("data-page-toc-link") || "";
                const grpKey = anchor.getAttribute("data-page-toc-group-key") || "";
                const ref = itemRefById.get(linkId);
                if (!ref) return;

                const fc = contentArea.querySelector(".v2-filter-container");
                if (fc && typeof fc.__exitFlatView === "function") fc.__exitFlatView();
                if (fc && typeof fc.__exitCardsView === "function") fc.__exitCardsView();

                const subSel = contentArea.querySelector(".v2-subtopic-select");
                if (subSel && subSel.value && subSel.value !== "all") {
                    subSel.value = "all";
                    if (typeof subSel.dispatchEvent === "function") {
                        subSel.dispatchEvent({ type: "change" });
                    }
                }

                const targetEl = ref.item.targetEl;
                if (isInsideHiddenWrap(targetEl)) {
                    const rb = descriptor.getResetBtn();
                    if (rb) rb.click();
                }

                if (grpKey) setGroupOpen(grpKey, true);
                if (typeof ref.item.onNavigate === "function") ref.item.onNavigate();

                try {
                    const url = new URL(window.location.href);
                    url.hash = `#${linkId}`;
                    window.history.replaceState(null, "", url.pathname + url.search + url.hash);
                } catch (_) {
                    // Ignore sandboxed history errors.
                }

                setActiveLink(linkId);
                if (targetEl && typeof targetEl.scrollIntoView === "function") {
                    targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
                }
                if (targetEl && typeof targetEl.focus === "function") {
                    try {
                        targetEl.focus({ preventScroll: true });
                    } catch (_) {
                        try { targetEl.focus(); } catch (__) {}
                    }
                }
            }
        });

        window.__nbSyncPageToc = syncPageTocState;
        syncExpandBtn();
        syncPageTocState();

        const hashId = (window.location && window.location.hash) ? window.location.hash.slice(1) : "";
        if (hashId && itemRefById.has(hashId)) {
            setActiveLink(hashId);
            setGroupOpen(itemRefById.get(hashId).grpKey, true);
        } else if (allLinks.length > 0) {
            setActiveLink(allLinks[0].getAttribute("data-page-toc-link") || "");
        }

        // Scrollspy: native CSS scroll-target-group when supported, IntersectionObserver fallback otherwise.
        const supportsScrollTargetGroup =
            typeof CSS !== "undefined" &&
            typeof CSS.supports === "function" &&
            CSS.supports("scroll-target-group: auto");
        if (supportsScrollTargetGroup) {
            const onScrollEnd = () => {
                let currentId = "";
                for (let i = 0; i < allLinks.length; i++) {
                    try {
                        if (allLinks[i].matches(":target-current")) {
                            currentId = allLinks[i].getAttribute("data-page-toc-link") || "";
                        }
                    } catch (_) {}
                }
                if (currentId) setActiveLink(currentId);
            };
            window.__nbPageTocScrollEnd = onScrollEnd;
            document.addEventListener("scrollend", onScrollEnd);
        } else if (typeof IntersectionObserver !== "undefined" && targetEntries.length > 0) {
            const linkByTargetEl = new Map();
            targetEntries.forEach(te => {
                if (te.targetEl && !linkByTargetEl.has(te.targetEl)) {
                    linkByTargetEl.set(te.targetEl, te.id);
                }
            });
            window.__nbPageTocObserver = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        const hitId = linkByTargetEl.get(entry.target);
                        if (hitId) setActiveLink(hitId);
                    }
                });
            }, { rootMargin: "-16% 0px -70% 0px", threshold: 0 });
            linkByTargetEl.forEach((_id, el) => window.__nbPageTocObserver.observe(el));
        }
    }

    // Mobile & vertical-tablet (< 60em) floating "Sections · N" button + native <dialog> drawer
    // that temporarily mounts the live #nb-page-toc or #nb-bp-toc so counts and filters stay synced.
    function ensureMobileTocDialog() {
        let dialog = document.getElementById("nb-mob-toc-dialog");
        let triggerBtn = document.getElementById("nb-mob-toc-btn");
        if (!triggerBtn) {
            triggerBtn = document.createElement("button");
            triggerBtn.type = "button";
            triggerBtn.id = "nb-mob-toc-btn";
            triggerBtn.className = "nb-mob-toc-btn";
            triggerBtn.setAttribute("aria-expanded", "false");
            triggerBtn.setAttribute("aria-controls", "nb-mob-toc-dialog");
            triggerBtn.innerHTML = '<span>📑 Sections</span><span id="nb-mob-toc-count" class="nb-bp-toc__total">0</span>';
            triggerBtn.hidden = true;
            document.body.appendChild(triggerBtn);
        }
        if (!dialog) {
            dialog = document.createElement("dialog");
            dialog.id = "nb-mob-toc-dialog";
            dialog.className = "nb-mob-toc-dialog";
            dialog.setAttribute("aria-labelledby", "nb-mob-toc-title");
            dialog.innerHTML = `
                <div class="nb-mob-toc-sheet">
                    <div class="nb-mob-toc-sheet__head">
                        <h2 id="nb-mob-toc-title" class="nb-mob-toc-sheet__title">Sections</h2>
                        <button type="button" class="nb-mob-toc-close" aria-label="Close sections drawer">&times;</button>
                    </div>
                    <div class="nb-mob-toc-sheet__body"></div>
                </div>
            `;
            document.body.appendChild(dialog);
        }
        return { dialog, triggerBtn };
    }

    function initMobileTocDrawer() {
        const secSidebar = document.querySelector(".md-sidebar--secondary");
        const secNav = secSidebar ? (secSidebar.querySelector(".md-nav--secondary") || secSidebar) : null;
        const activeToc = document.getElementById("nb-page-toc") || document.getElementById("nb-bp-toc");

        const existingBtn = document.getElementById("nb-mob-toc-btn");
        const existingDlg = document.getElementById("nb-mob-toc-dialog");
        if (!activeToc || !secNav) {
            if (existingBtn) {
                existingBtn.hidden = true;
                existingBtn.setAttribute("hidden", "");
                existingBtn.setAttribute("aria-expanded", "false");
            }
            if (existingDlg && existingDlg.open) {
                if (typeof existingDlg.close === "function") existingDlg.close();
                else existingDlg.open = false;
            }
            return;
        }

        const { dialog, triggerBtn } = ensureMobileTocDialog();
        const sheet = dialog.querySelector(".nb-mob-toc-sheet");
        const sheetTitle = dialog.querySelector("#nb-mob-toc-title");
        const sheetBody = dialog.querySelector(".nb-mob-toc-sheet__body");
        const closeBtn = dialog.querySelector(".nb-mob-toc-close");

        triggerBtn.hidden = false;
        triggerBtn.removeAttribute("hidden");
        triggerBtn.setAttribute("aria-expanded", "false");
        syncMobileTocCount();

        window.__nbMobTocState = { activeToc, homeNav: secNav, triggerBtn, dialog, sheetBody, openedAt: 0 };

        const restoreActiveToc = () => {
            const st = window.__nbMobTocState;
            if (!st) return;
            if (st.activeToc && st.homeNav && st.activeToc.parentNode !== st.homeNav) {
                st.homeNav.appendChild(st.activeToc);
            }
            if (st.triggerBtn) st.triggerBtn.setAttribute("aria-expanded", "false");
        };

        const closeDrawer = () => {
            if (dialog.open) {
                if (typeof dialog.close === "function") dialog.close();
                else {
                    dialog.open = false;
                    restoreActiveToc();
                }
            } else {
                restoreActiveToc();
            }
        };

        if (dialog.dataset.bound !== "1") {
            dialog.dataset.bound = "1";
            triggerBtn.addEventListener("click", () => {
                const st = window.__nbMobTocState;
                if (!st || !st.activeToc || !st.sheetBody) return;
                st.openedAt = Date.now();
                const headingEl = st.activeToc.querySelector(".nb-bp-toc__heading");
                if (sheetTitle && headingEl) {
                    const txt = (headingEl.textContent || "").replace(/\d+\s*$/, "").trim();
                    sheetTitle.textContent = txt || "Sections";
                }
                st.sheetBody.appendChild(st.activeToc);
                st.triggerBtn.setAttribute("aria-expanded", "true");
                if (typeof dialog.showModal === "function") dialog.showModal();
                else dialog.open = true;
            });

            if (closeBtn) {
                closeBtn.addEventListener("click", () => {
                    const st = window.__nbMobTocState;
                    if (st && Date.now() - st.openedAt < 120) return;
                    closeDrawer();
                });
            }

            dialog.addEventListener("click", (e) => {
                const tgt = e.target;
                if (sheet && tgt && typeof sheet.contains === "function" && !sheet.contains(tgt)) {
                    closeDrawer();
                    return;
                }
                if (tgt && tgt.closest && (
                    tgt.closest("[data-page-toc-link]") ||
                    tgt.closest("[data-bp-toc-track]") ||
                    tgt.closest("[data-bp-toc-cat]") ||
                    tgt.closest("[data-bp-toc-global-cat]")
                )) {
                    closeDrawer();
                }
            });

            dialog.addEventListener("close", restoreActiveToc);

            if (typeof window.matchMedia === "function") {
                try {
                    const mq = window.matchMedia("(min-width: 60em)");
                    const onMq = (ev) => {
                        if (ev.matches && dialog.open) closeDrawer();
                    };
                    if (typeof mq.addEventListener === "function") mq.addEventListener("change", onMq);
                } catch (_) {}
            }
        }
    }

    function initStartHereAndDecisionMatrix() {
        const wrap = document.querySelector(".nb-start-tracks-wrap");
        const toggleBtn = document.getElementById("nb-start-tracks-toggle");
        if (wrap && toggleBtn && toggleBtn.dataset.nbBound !== "1") {
            toggleBtn.dataset.nbBound = "1";
            const detailsList = Array.from(wrap.querySelectorAll("details"));
            const syncToggleLabel = () => {
                const n = detailsList.length;
                const allOpen = n > 0 && detailsList.every((d) => d.open);
                toggleBtn.setAttribute("aria-expanded", allOpen ? "true" : "false");
                toggleBtn.textContent = allOpen
                    ? `Collapse all ${n} tracks`
                    : `Expand all ${n} tracks`;
            };
            toggleBtn.addEventListener("click", () => {
                const allOpen = detailsList.length > 0 && detailsList.every((d) => d.open);
                const nextOpen = !allOpen;
                detailsList.forEach((d) => {
                    d.open = nextOpen;
                });
                syncToggleLabel();
            });
            detailsList.forEach((d) => {
                d.addEventListener("toggle", syncToggleLabel);
            });
            syncToggleLabel();
        }

        const dmControls = document.getElementById("nb-dm-controls");
        const dmInput = document.getElementById("nb-dm-search");
        if (dmControls && dmInput && dmInput.dataset.nbBound !== "1") {
            dmInput.dataset.nbBound = "1";
            const dmClear = document.getElementById("nb-dm-clear");
            const dmReset = document.getElementById("nb-dm-reset");
            const dmStatus = document.getElementById("nb-dm-status");
            const dmEmpty = document.getElementById("nb-dm-empty");
            const dmDetails = dmControls.closest("details");
            const dmTbody = dmDetails ? dmDetails.querySelector("tbody") : null;
            const dmRows = dmTbody ? Array.from(dmTbody.querySelectorAll("tr")) : [];
            const dmTotal = dmRows.length;
            const dmRowTexts = dmRows.map((row) => (row.textContent || "").toLowerCase());

            const applyDmFilter = () => {
                const raw = (dmInput.value || "").trim();
                const q = raw.toLowerCase();
                let visible = 0;
                for (let i = 0; i < dmRows.length; i += 1) {
                    const match = !q || dmRowTexts[i].indexOf(q) !== -1;
                    dmRows[i].hidden = !match;
                    if (match) visible += 1;
                }
                if (dmClear) dmClear.hidden = !raw;
                if (dmReset) dmReset.hidden = !raw;
                if (dmStatus) {
                    dmStatus.innerHTML = `Showing <strong>${visible}</strong> of ${dmTotal} scenarios`;
                }
                if (dmEmpty) dmEmpty.hidden = visible > 0 || dmTotal === 0;
            };

            dmInput.addEventListener("input", applyDmFilter);
            dmInput.addEventListener("keydown", (ev) => {
                if (ev.key === "Escape" && dmInput.value) {
                    ev.preventDefault();
                    dmInput.value = "";
                    applyDmFilter();
                }
            });
            const clearFn = () => {
                dmInput.value = "";
                applyDmFilter();
                if (typeof dmInput.focus === "function") dmInput.focus();
            };
            if (dmClear) dmClear.addEventListener("click", clearFn);
            if (dmReset) dmReset.addEventListener("click", clearFn);
            applyDmFilter();
        }
    }

    function init() {
        pruneDetachedShareSyncers();
        initFilterWidget();
        initBlueprintGallery();
        initVideoHubCatalogFilter();
        initRankedDrawerWatchButtons();
        initTopicMapFilter();
        initDigestFilter();
        initTagsIndexFilter();
        initHomepageHeroAndQuerySearch();
        initStartHereAndDecisionMatrix();
        initPrimaryNavSidebar();
        syncContextualV1Bridge();
        syncQuickNavActiveState();
        initUniversalRightSidebarToc();
        initMobileTocDrawer();
        initResponsiveTables();
        initLazyVideos();
        openTargetVideoFromHash();
        ensureAiAtlasLoaded();
        initAdvisorTriggers();
    }

    bindTagClicksOnce();
    bindCatIntelActionsOnce();
    bindVideoCopyOnce();
    bindVideoHashOnce();
    bindSlashShortcutOnce();
    bindBlueprintLightboxOnce();
    bindVideoTheatreOnce();

    if (typeof window.document$ !== "undefined" && typeof window.document$.subscribe === "function") {
        window.document$.subscribe(init);
    } else {
        document.addEventListener("DOMContentLoaded", init);
    }
})();

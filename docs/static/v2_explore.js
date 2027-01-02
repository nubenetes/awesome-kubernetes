// Nubenetes V2 — Global Cross-Portal Resource Explorer (/explore/)
// Zero-cost client-side engine over /api/explore-index.json supporting:
//   - Scope switching (All, Curated Links, Blueprints, Videos)
//   - 7 Use-Case Smart Lenses (Fresh, Enterprise Ready, Rising OSS, EU Sovereign, License Risk, Deep Dives, Classics)
//   - Arbitrary Year Range + Match Active Push + Include Undated controls
//   - Structured Query DSL (reuses window.NubenetesQueryDSL from v2_filter.js)
//   - Multi-facet filtering, 5 sort modes, batched rendering & Markdown/CSV/JSON export.

(function () {
    "use strict";

    var FLAG_GITHUB = 1;
    var FLAG_VIDEO = 2;
    var FLAG_OFFICIAL_DOCS = 4;
    var FLAG_ARCHIVED = 8;
    var FLAG_LEGACY = 16;
    var FLAG_ARCHITECT_LEVEL = 32;
    var FLAG_GUIDE = 64;
    var FLAG_CASE_STUDY = 128;
    var FLAG_SPANISH = 256;
    var FLAG_SOVEREIGN_EU = 512;

    var CODE_TO_LIC_KIND = ["", "permissive", "restrictive", "copyleft", "other"];
    var CODE_TO_CNCF = ["", "graduated", "incubating", "sandbox", "archived"];
    var BATCH_SIZE = 60;

    var __indexPromise = null;

    function escapeHtml(str) {
        return String(str == null ? "" : str)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
    }

    function formatStars(n) {
        if (!Number.isFinite(n) || n < 0) return "";
        if (n >= 1000) return (n / 1000).toFixed(1).replace(/\.0$/, "") + "k";
        return String(n);
    }

    function loadExploreIndex() {
        if (__indexPromise) return __indexPromise;
        __indexPromise = fetch("/api/explore-index.json", { credentials: "same-origin" })
            .then(function (resp) {
                if (!resp.ok) throw new Error("HTTP " + resp.status);
                return resp.json();
            })
            .then(unpackIndex);
        return __indexPromise;
    }

    function unpackIndex(raw) {
        var dims = Array.isArray(raw.dimensions) ? raw.dimensions : [];
        var cats = Array.isArray(raw.categories) ? raw.categories : [];
        var lics = Array.isArray(raw.licenses) ? raw.licenses : [""];
        var tags = Array.isArray(raw.tags) ? raw.tags : [];
        var meta = raw.meta || {};
        var curYear = Number(meta.current_year) || new Date().getFullYear();

        var catBySlug = {};
        var catOptions = cats.map(function (c, idx) {
            var obj = { idx: idx, slug: c[0], title: c[1], dimIdx: c[2], dim: dims[c[2]] || "" };
            catBySlug[obj.slug] = obj;
            return obj;
        });

        var resources = (raw.resources || []).map(function (row) {
            var cat = catOptions[row[2]] || { slug: "", title: "", dim: "" };
            var pubY = Number(row[3]) || 0;
            var pushedYM = row[4] || "";
            var pushY = pushedYM.length >= 4 ? parseInt(pushedYM.slice(0, 4), 10) || 0 : 0;
            var addedYM = row[5] || "";
            var flags = Number(row[11]) || 0;
            var itemTags = (row[12] || []).map(function (ti) { return tags[ti] || ""; }).filter(Boolean);
            var title = row[0] || "";
            var summary = row[13] || "";
            var lic = lics[row[8]] || "";
            var licKind = CODE_TO_LIC_KIND[row[9]] || "";
            var cncf = CODE_TO_CNCF[row[10]] || "";

            return {
                kind: "resource",
                title: title,
                url: row[1] || "",
                catSlug: cat.slug,
                catTitle: cat.title,
                dimension: cat.dim,
                publishedYear: pubY,
                pushedYM: pushedYM,
                pushedYear: pushY,
                effectiveYear: Math.max(pubY, pushY),
                year: Math.max(pubY, pushY),
                addedYM: addedYM,
                impactStars: Number(row[6]) || 0,
                ghStars: Number(row[7]),
                license: lic,
                licenseKind: licKind,
                cncfStatus: cncf,
                flags: flags,
                isGitHub: Boolean(flags & FLAG_GITHUB),
                isVideo: Boolean(flags & FLAG_VIDEO),
                isOfficialDocs: Boolean(flags & FLAG_OFFICIAL_DOCS),
                isArchived: Boolean(flags & FLAG_ARCHIVED),
                isLegacy: Boolean(flags & FLAG_LEGACY),
                level: (flags & FLAG_ARCHITECT_LEVEL) ? "architect" : "",
                isGuide: Boolean(flags & FLAG_GUIDE),
                isCaseStudy: Boolean(flags & FLAG_CASE_STUDY),
                isSpanish: Boolean(flags & FLAG_SPANISH),
                isSovereign: Boolean(flags & FLAG_SOVEREIGN_EU),
                tags: itemTags,
                summary: summary,
                text: (title + " " + summary + " " + cat.title + " " + cat.slug + " " + cat.dim + " " + lic + " " + cncf + " " + itemTags.join(" ")).toLowerCase()
            };
        });

        var blueprints = (raw.blueprints || []).map(function (b) {
            var title = b[0] || "";
            var catSlug = b[3] || "";
            var catTitle = b[4] || "";
            var clouds = Array.isArray(b[7]) ? b[7] : [];
            var roles = Array.isArray(b[8]) ? b[8] : [];
            var summary = b[9] || "";
            return {
                kind: "blueprint",
                title: title,
                url: b[1] || "/blueprints/",
                svgUrl: b[2] || "",
                catSlug: catSlug,
                catTitle: catTitle,
                dimension: (catBySlug[catSlug] && catBySlug[catSlug].dim) || "",
                trackNum: Number(b[5]) || 0,
                trackTitle: b[6] || "",
                clouds: clouds,
                roles: roles,
                publishedYear: curYear,
                pushedYM: "",
                pushedYear: 0,
                effectiveYear: curYear,
                year: curYear,
                addedYM: "",
                impactStars: 5,
                ghStars: -1,
                license: "",
                licenseKind: "",
                cncfStatus: "",
                isGitHub: false,
                isVideo: false,
                isOfficialDocs: true,
                isArchived: false,
                isLegacy: false,
                level: "architect",
                isGuide: true,
                isCaseStudy: false,
                isSpanish: false,
                isSovereign: /sovereign|dora|eu/i.test(title + " " + clouds.join(" ")),
                tags: ["[BLUEPRINT]"].concat(clouds.map(function (c) { return "[" + c.toUpperCase() + "]"; })),
                summary: summary,
                text: (title + " " + summary + " " + catTitle + " " + catSlug + " " + (b[6] || "") + " " + clouds.join(" ") + " " + roles.join(" ") + " blueprint svg diagram").toLowerCase()
            };
        });

        var videos = (raw.videos || []).map(function (v) {
            var title = v[0] || "";
            var catSlug = v[2] || "";
            var cat = catBySlug[catSlug] || { title: catSlug, dim: "" };
            return {
                kind: "video",
                title: title,
                url: v[1] || "",
                catSlug: catSlug,
                catTitle: cat.title,
                dimension: cat.dim,
                hubUrl: v[3] || ("/" + catSlug + "/"),
                publishedYear: curYear,
                pushedYM: "",
                pushedYear: 0,
                effectiveYear: curYear,
                year: curYear,
                addedYM: "",
                impactStars: 4,
                ghStars: -1,
                license: "",
                licenseKind: "",
                cncfStatus: "",
                isGitHub: false,
                isVideo: true,
                isOfficialDocs: false,
                isArchived: false,
                isLegacy: false,
                level: "",
                isGuide: true,
                isCaseStudy: false,
                isSpanish: /\[es\]|spanish|español/i.test(title),
                isSovereign: /sovereign|dora|eu/i.test(title),
                tags: ["[VIDEO]"],
                summary: "Curated companion video series in " + cat.title,
                text: (title + " " + cat.title + " " + catSlug + " " + cat.dim + " video playlist course").toLowerCase()
            };
        });

        return {
            meta: meta,
            curYear: curYear,
            freshMinYear: Number(meta.fresh_min_year) || (curYear - 2),
            dims: dims,
            cats: catOptions,
            resources: resources,
            blueprints: blueprints,
            videos: videos
        };
    }

    function toMarkdownList(items) {
        return items.slice(0, 100).map(function (it) {
            var yr = it.publishedYear > 0 ? "**(" + it.publishedYear + ")** " : "";
            var meta = [];
            if (it.pushedYM) meta.push("push:" + it.pushedYM);
            if (it.ghStars >= 0) meta.push("⭐" + formatStars(it.ghStars));
            if (it.license) meta.push(it.license);
            if (it.cncfStatus) meta.push("CNCF " + it.cncfStatus);
            var suffix = meta.length ? " `[" + meta.join(" | ") + "]`" : "";
            var sum = it.summary ? " — " + it.summary : "";
            var url = it.url.indexOf("/") === 0 ? "https://nubenetes.com" + it.url : it.url;
            return "- " + yr + "[" + it.title + "](" + url + ")" + suffix + sum;
        }).join("\n");
    }

    function csvCell(v) {
        var s = String(v == null ? "" : v);
        if (/[",\n\r]/.test(s)) return '"' + s.replace(/"/g, '""') + '"';
        return s;
    }

    function toCsv(items) {
        var header = ["kind", "title", "url", "dimension", "category", "published_year", "pushed_at", "added_at", "impact_stars", "gh_stars", "license", "license_kind", "cncf_status", "archived", "summary"];
        var rows = [header.join(",")];
        items.forEach(function (it) {
            var url = it.url.indexOf("/") === 0 ? "https://nubenetes.com" + it.url : it.url;
            rows.push([
                it.kind, it.title, url, it.dimension, it.catSlug,
                it.publishedYear || "", it.pushedYM || "", it.addedYM || "",
                it.impactStars || "", it.ghStars >= 0 ? it.ghStars : "",
                it.license || "", it.licenseKind || "", it.cncfStatus || "",
                it.isArchived ? "true" : "false", it.summary || ""
            ].map(csvCell).join(","));
        });
        return rows.join("\n") + "\n";
    }

    function triggerDownload(filename, content, mime) {
        try {
            var blob = new Blob([content], { type: mime });
            var url = URL.createObjectURL(blob);
            var a = document.createElement("a");
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
        } catch (_) {}
    }

    function renderCardHtml(it) {
        var href = it.url || "#";
        var isExt = /^https?:\/\//.test(href);
        var extAttrs = isExt ? ' target="_blank" rel="noopener noreferrer"' : "";
        var badges = [];

        if (it.kind === "blueprint") {
            badges.push('<span class="md-tag md-tag--primary">📐 BLUEPRINT</span>');
        } else if (it.kind === "video") {
            badges.push('<span class="md-tag md-tag--info">🎥 VIDEO</span>');
        }
        if (it.publishedYear > 0) {
            badges.push('<span class="nb-exp-year">' + it.publishedYear + '</span>');
        }
        if (it.pushedYM) {
            badges.push('<span class="md-tag md-tag--success" title="Last GitHub push">🟢 ' + escapeHtml(it.pushedYM) + '</span>');
        }
        if (it.ghStars >= 0) {
            badges.push('<span class="md-tag md-tag--info">⭐ ' + escapeHtml(formatStars(it.ghStars)) + '</span>');
        }
        if (it.cncfStatus) {
            var cc = it.cncfStatus === "graduated" ? "success" : (it.cncfStatus === "incubating" ? "primary" : "info");
            badges.push('<span class="md-tag md-tag--' + cc + '">[CNCF ' + escapeHtml(it.cncfStatus.toUpperCase()) + ']</span>');
        }
        if (it.isArchived) {
            badges.push('<span class="md-tag md-tag--warning">📦 ARCHIVED</span>');
        }
        if (it.license) {
            var lc = it.licenseKind === "restrictive" ? "critical" : "info";
            badges.push('<span class="md-tag md-tag--' + lc + '">⚖️ ' + escapeHtml(it.license) + '</span>');
        }
        if (it.impactStars >= 4 && it.kind === "resource") {
            badges.push('<span class="nb-exp-impact">' + "🌟".repeat(Math.min(5, it.impactStars)) + '</span>');
        }
        if (it.catSlug) {
            badges.push('<a class="nb-exp-cat-pill" href="/' + escapeHtml(it.catSlug) + '/">' + escapeHtml(it.catTitle || it.catSlug) + '</a>');
        }

        var extraAction = "";
        if (it.kind === "blueprint" && it.svgUrl) {
            extraAction = '<a class="nb-exp-action-link" href="' + escapeHtml(it.svgUrl) + '" target="_blank" rel="noopener noreferrer">Open SVG ↗</a>';
        } else if (it.kind === "video" && it.hubUrl) {
            extraAction = '<a class="nb-exp-action-link" href="' + escapeHtml(it.hubUrl) + '">Category Hub →</a>';
        }

        return '<article class="nb-exp-card nb-exp-card--' + escapeHtml(it.kind) + '">'
            + '<div class="nb-exp-card__head">'
            + '<a class="nb-exp-card__title" href="' + escapeHtml(href) + '"' + extAttrs + '>' + escapeHtml(it.title) + '</a>'
            + extraAction
            + '</div>'
            + (it.summary ? '<p class="nb-exp-card__desc">' + escapeHtml(it.summary) + '</p>' : '')
            + '<div class="nb-exp-card__meta">' + badges.join(" ") + '</div>'
            + '</article>';
    }

    function bindMcpPingButton(pingBtn, pingOut, endpointOverride) {
        if (!pingBtn || !pingOut || pingBtn.dataset.pingBound === "1") return;
        pingBtn.dataset.pingBound = "1";
        pingBtn.addEventListener("click", function () {
            var endpoint = endpointOverride || pingBtn.getAttribute("data-mcp-url") || "";
            if (!endpoint) return;
            pingOut.textContent = "Testing live MCP endpoint…";
            pingOut.className = "nb-mcp-ping-out";
            var started = Date.now();
            fetch(endpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json", "Accept": "application/json" },
                body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/list" })
            }).then(function (resp) {
                if (!resp.ok) throw new Error("HTTP " + resp.status);
                return resp.json();
            }).then(function (payload) {
                var ms = Math.max(1, Date.now() - started);
                var tools = (payload && payload.result && Array.isArray(payload.result.tools)) ? payload.result.tools : [];
                pingOut.className = "nb-mcp-ping-out is-ok";
                pingOut.textContent = "Online (" + ms + " ms) · " + tools.length + " tools ready: " + tools.map(function (x) { return x.name; }).join(", ");
            }).catch(function (err) {
                pingOut.className = "nb-mcp-ping-out is-err";
                pingOut.textContent = "Check failed: " + (err && err.message ? err.message : "network error");
            });
        });
    }

    function initExploreApp() {
        bindGlobalCopyHandlers();
        registerWebMcpTools();
        var guidePingBtn = document.getElementById("nb-mcp-guide-ping-btn");
        var guidePingOut = document.getElementById("nb-mcp-guide-ping-out");
        if (guidePingBtn && guidePingOut) {
            bindMcpPingButton(guidePingBtn, guidePingOut, "");
        }
        var root = document.getElementById("nb-explore-app");
        if (!root || root.dataset.bound === "1") return;
        root.dataset.bound = "1";

        var scopeBtns = Array.from(root.querySelectorAll("[data-exp-scope]"));
        var lensBtns = Array.from(root.querySelectorAll("[data-exp-lens]"));
        var horizonBtns = Array.from(root.querySelectorAll("[data-exp-horizon]"));
        var ymodeBtns = Array.from(root.querySelectorAll("[data-exp-ymode]"));
        var facetBtns = Array.from(root.querySelectorAll("[data-exp-f]"));
        var searchInput = root.querySelector("#nb-exp-search");
        var clearBtn = root.querySelector("#nb-exp-clear");
        var dimSelect = root.querySelector("#nb-exp-dim");
        var catSelect = root.querySelector("#nb-exp-cat");
        var y1Input = root.querySelector("#nb-exp-y1");
        var y2Input = root.querySelector("#nb-exp-y2");
        var sortSelect = root.querySelector("#nb-exp-sort");
        var statusEl = root.querySelector("#nb-exp-status");
        var resultsEl = root.querySelector("#nb-exp-results");
        var moreBtn = root.querySelector("#nb-exp-more");
        var resetBtn = root.querySelector("#nb-exp-reset");
        var shareBtn = root.querySelector("#nb-exp-share");
        var copyMdBtn = root.querySelector("#nb-exp-copy-md");
        var dlCsvBtn = root.querySelector("#nb-exp-dl-csv");
        var dlJsonBtn = root.querySelector("#nb-exp-dl-json");
        var dslChips = Array.from(root.querySelectorAll(".v2-dsl-chip"));

        var state = {
            scope: "all",
            lens: "",
            dim: "all",
            cat: "all",
            y1: "",
            y2: "",
            ymode: "eff",
            onlyUndated: false,
            sort: "impact",
            q: "",
            facets: new Set(["INCLUDE_PUSH"])
        };

        var idxData = null;
        var lastMatches = [];
        var shownLimit = BATCH_SIZE;

        function populateSelects(data) {
            if (dimSelect) {
                dimSelect.innerHTML = '<option value="all">All ' + data.dims.length + ' Dimensions</option>'
                    + data.dims.map(function (d) {
                        return '<option value="' + escapeHtml(d) + '">' + escapeHtml(d) + '</option>';
                    }).join("");
            }
            populateCatSelect(data);
        }

        function populateCatSelect(data) {
            if (!catSelect) return;
            var filtered = state.dim === "all"
                ? data.cats
                : data.cats.filter(function (c) { return c.dim === state.dim; });
            var cur = state.cat;
            catSelect.innerHTML = '<option value="all">All ' + filtered.length + ' Category Hubs</option>'
                + filtered.slice().sort(function (a, b) { return a.title.localeCompare(b.title); }).map(function (c) {
                    return '<option value="' + escapeHtml(c.slug) + '">' + escapeHtml(c.title) + '</option>';
                }).join("");
            if (filtered.some(function (c) { return c.slug === cur; })) {
                catSelect.value = cur;
            } else {
                state.cat = "all";
                catSelect.value = "all";
            }
        }

        function hydrateFromUrl() {
            try {
                var p = new URLSearchParams(window.location.search);
                if (p.get("q")) state.q = p.get("q").trim();
                if (p.get("scope")) state.scope = p.get("scope").trim();
                if (p.get("lens")) state.lens = p.get("lens").trim();
                if (p.get("dim")) state.dim = p.get("dim").trim();
                if (p.get("cat")) state.cat = p.get("cat").trim();
                if (p.get("y1")) state.y1 = p.get("y1").trim();
                if (p.get("y2")) state.y2 = p.get("y2").trim();
                if (p.get("last")) {
                    var lastRaw = p.get("last").trim().toLowerCase();
                    var curYr = new Date().getFullYear();
                    if (lastRaw === "this" || lastRaw === "0y") {
                        state.y1 = String(curYr);
                        state.y2 = String(curYr);
                    } else {
                        var lm = lastRaw.match(/^(\d{1,2})y$/);
                        if (lm) {
                            state.y1 = String(curYr - parseInt(lm[1], 10));
                            state.y2 = String(curYr);
                        }
                    }
                }
                if (p.get("ymode")) {
                    var ym = p.get("ymode").trim().toLowerCase();
                    if (ym === "eff" || ym === "pub" || ym === "push") state.ymode = ym;
                }
                if (p.get("undated")) {
                    var ud = p.get("undated").trim().toLowerCase();
                    if (ud === "only") state.onlyUndated = true;
                    else if (ud === "1" || ud === "true") state.facets.add("INCLUDE_UNDATED");
                }
                if (p.get("sort")) state.sort = p.get("sort").trim();
                if (p.has("f")) {
                    state.facets = new Set();
                    (p.get("f") || "").split(",").forEach(function (k) {
                        var ck = k.trim();
                        if (ck) state.facets.add(ck);
                    });
                }
            } catch (_) {}
        }

        function syncControls() {
            scopeBtns.forEach(function (b) {
                b.setAttribute("aria-pressed", String(b.getAttribute("data-exp-scope") === state.scope));
            });
            lensBtns.forEach(function (b) {
                b.setAttribute("aria-pressed", String(b.getAttribute("data-exp-lens") === state.lens));
            });
            facetBtns.forEach(function (b) {
                b.setAttribute("aria-pressed", String(state.facets.has(b.getAttribute("data-exp-f"))));
            });
            var curYr = (idxData && idxData.curYear) ? idxData.curYear : new Date().getFullYear();
            var classicMax = curYr - 6;
            var y1n = state.y1 ? parseInt(state.y1, 10) : 0;
            var y2n = state.y2 ? parseInt(state.y2, 10) : 0;
            var lo = (y1n > 0 && y2n > 0) ? Math.min(y1n, y2n) : y1n;
            var hi = (y1n > 0 && y2n > 0) ? Math.max(y1n, y2n) : y2n;
            horizonBtns.forEach(function (b) {
                var hk = b.getAttribute("data-exp-horizon") || "all";
                var active = false;
                if (hk === "all") active = !state.onlyUndated && lo === 0 && hi === 0;
                else if (hk === "undated") active = Boolean(state.onlyUndated);
                else if (hk === "classic") active = !state.onlyUndated && lo === 0 && hi === classicMax;
                else if (hk === "0y") active = !state.onlyUndated && lo === curYr && hi === curYr;
                else {
                    var rm = hk.match(/^(\d+)y$/);
                    if (rm) active = !state.onlyUndated && lo === curYr - parseInt(rm[1], 10) && hi === curYr;
                }
                b.setAttribute("aria-pressed", String(active));
            });
            ymodeBtns.forEach(function (b) {
                b.setAttribute("aria-pressed", String((b.getAttribute("data-exp-ymode") || "eff") === state.ymode));
            });
            if (searchInput && searchInput.value !== state.q) searchInput.value = state.q;
            if (clearBtn) clearBtn.hidden = !state.q;
            if (dimSelect) dimSelect.value = state.dim;
            if (catSelect) catSelect.value = state.cat;
            if (y1Input) y1Input.value = state.y1;
            if (y2Input) y2Input.value = state.y2;
            if (sortSelect) sortSelect.value = state.sort;
        }

        function syncUrl() {
            try {
                var url = new URL(window.location.href);
                var setOrDel = function (k, v, def) {
                    if (v && v !== def) url.searchParams.set(k, v);
                    else url.searchParams.delete(k);
                };
                setOrDel("q", state.q, "");
                setOrDel("scope", state.scope, "all");
                setOrDel("lens", state.lens, "");
                setOrDel("dim", state.dim, "all");
                setOrDel("cat", state.cat, "all");
                setOrDel("y1", state.onlyUndated ? "" : state.y1, "");
                setOrDel("y2", state.onlyUndated ? "" : state.y2, "");
                setOrDel("ymode", state.ymode, "eff");
                setOrDel("undated", state.onlyUndated ? "only" : "", "");
                url.searchParams.delete("last");
                setOrDel("sort", state.sort, "impact");
                var fArr = Array.from(state.facets).sort();
                var fStr = fArr.join(",");
                setOrDel("f", fStr, "INCLUDE_PUSH");
                window.history.replaceState(null, "", url.pathname + url.search + url.hash);
            } catch (_) {}
        }

        function matchesLens(it, lens, curYear, freshMinY) {
            if (!lens) return true;
            if (lens === "fresh") {
                return it.kind === "blueprint" || it.kind === "video" || it.effectiveYear >= freshMinY;
            }
            if (lens === "enterprise") {
                if (it.kind !== "resource") return it.kind === "blueprint";
                var isStable = it.tags.some(function (t) { return t === "[DE FACTO STANDARD]" || t === "[ENTERPRISE-STABLE]"; });
                var isOpen = Boolean(it.cncfStatus) || it.licenseKind === "permissive" || it.isOfficialDocs;
                return isStable && isOpen && !it.isArchived && !it.isLegacy;
            }
            if (lens === "rising") {
                return it.kind === "resource" && it.isGitHub && !it.isArchived && it.pushedYear >= curYear - 1
                    && (it.tags.indexOf("[EMERGING]") !== -1 || it.ghStars >= 200);
            }
            if (lens === "sovereign") {
                return it.isSovereign || /eu-sovereign|eu-cloud|neoclouds-europe/.test(it.catSlug);
            }
            if (lens === "license-risk") {
                return it.kind === "resource" && it.licenseKind === "restrictive";
            }
            if (lens === "deep-dives") {
                return it.kind === "blueprint" || (it.impactStars >= 5 && (it.isGuide || it.isCaseStudy || it.level === "architect"));
            }
            if (lens === "classics") {
                return it.kind === "resource" && it.effectiveYear > 0 && it.effectiveYear <= curYear - 6;
            }
            return true;
        }

        function matchesFacets(it, curYear) {
            var f = state.facets;
            if (f.has("DE_FACTO") && it.tags.indexOf("[DE FACTO STANDARD]") === -1) return false;
            if (f.has("STABLE") && it.tags.indexOf("[ENTERPRISE-STABLE]") === -1) return false;
            if (f.has("EMERGING") && it.tags.indexOf("[EMERGING]") === -1) return false;
            if (f.has("CNCF") && !it.cncfStatus) return false;
            if (f.has("PERMISSIVE") && it.licenseKind !== "permissive") return false;
            if (f.has("RESTRICTIVE") && it.licenseKind !== "restrictive") return false;
            if (f.has("ACTIVE_PUSH") && it.pushedYear < curYear - 1) return false;
            if (f.has("NO_ARCHIVED") && (it.isArchived || it.isLegacy)) return false;
            if (f.has("GITHUB") && !it.isGitHub) return false;
            if (f.has("DOCS") && !it.isOfficialDocs) return false;
            if (f.has("GUIDE") && !it.isGuide) return false;
            if (f.has("CASE_STUDY") && !it.isCaseStudy) return false;
            if (f.has("STARS_5") && it.impactStars < 5) return false;
            if (f.has("GH_1K") && it.ghStars < 1000) return false;
            if (f.has("SPANISH") && !it.isSpanish) return false;
            return true;
        }

        function applyFilters(pushUrl) {
            if (!idxData) return;
            var dsl = window.NubenetesQueryDSL;
            var parsedQ = dsl ? dsl.parseQuery(state.q) : { terms: [], excludedTerms: [], operators: [], hasAny: false };
            var pool = [];
            if (state.scope === "all" || state.scope === "resources") pool = pool.concat(idxData.resources);
            if (state.scope === "all" || state.scope === "blueprints") pool = pool.concat(idxData.blueprints);
            if (state.scope === "all" || state.scope === "videos") pool = pool.concat(idxData.videos);

            var rawY1 = state.y1 ? parseInt(state.y1, 10) : 0;
            var rawY2 = state.y2 ? parseInt(state.y2, 10) : 0;
            var validY1 = (rawY1 >= 1990 && rawY1 <= 2100) ? rawY1 : 0;
            var validY2 = (rawY2 >= 1990 && rawY2 <= 2100) ? rawY2 : 0;
            var yMin = (validY1 > 0 && validY2 > 0) ? Math.min(validY1, validY2) : validY1;
            var yMax = (validY1 > 0 && validY2 > 0) ? Math.max(validY1, validY2) : validY2;
            var yMode = state.ymode || (state.facets.has("INCLUDE_PUSH") ? "eff" : "pub");
            var allowUndated = state.facets.has("INCLUDE_UNDATED");

            var matches = pool.filter(function (it) {
                if (state.dim !== "all" && it.dimension !== state.dim) return false;
                if (state.cat !== "all" && it.catSlug !== state.cat) return false;
                if (!matchesLens(it, state.lens, idxData.curYear, idxData.freshMinYear)) return false;
                if (!matchesFacets(it, idxData.curYear)) return false;
                if ((state.onlyUndated || yMin > 0 || yMax > 0) && it.kind === "resource") {
                    var yr = yMode === "pub" ? it.publishedYear : (yMode === "push" ? it.pushedYear : it.effectiveYear);
                    if (state.onlyUndated) {
                        if (yr > 0) return false;
                    } else if (!yr) {
                        if (!allowUndated) return false;
                    } else {
                        if (yMin > 0 && yr < yMin) return false;
                        if (yMax > 0 && yr > yMax) return false;
                    }
                }
                if (dsl && !dsl.matchesParsedQuery(it, parsedQ)) return false;
                return true;
            });

            var kindRank = { blueprint: 0, resource: 1, video: 2 };
            matches.sort(function (a, b) {
                if (state.sort === "newest") {
                    return (b.publishedYear - a.publishedYear) || (b.effectiveYear - a.effectiveYear) || (b.impactStars - a.impactStars);
                }
                if (state.sort === "pushed") {
                    return (b.pushedYM.localeCompare(a.pushedYM)) || (b.ghStars - a.ghStars) || (b.impactStars - a.impactStars);
                }
                if (state.sort === "added") {
                    return (b.addedYM.localeCompare(a.addedYM)) || (b.effectiveYear - a.effectiveYear);
                }
                if (state.sort === "stars") {
                    return (b.ghStars - a.ghStars) || (b.impactStars - a.impactStars) || (b.effectiveYear - a.effectiveYear);
                }
                return (b.impactStars - a.impactStars)
                    || ((kindRank[a.kind] || 9) - (kindRank[b.kind] || 9))
                    || (b.ghStars - a.ghStars)
                    || (b.effectiveYear - a.effectiveYear);
            });

            lastMatches = matches;
            shownLimit = BATCH_SIZE;
            renderResults();

            var isDirty = Boolean(
                state.q || state.lens || state.dim !== "all" || state.cat !== "all"
                || state.y1 || state.y2 || state.onlyUndated || state.ymode !== "eff"
                || state.scope !== "all" || state.sort !== "impact"
                || (state.facets.size !== 1 || !state.facets.has("INCLUDE_PUSH"))
            );
            if (resetBtn) resetBtn.hidden = !isDirty;
            if (pushUrl) syncUrl();
        }

        function renderResults() {
            if (!resultsEl || !statusEl) return;
            var total = lastMatches.length;
            var slice = lastMatches.slice(0, shownLimit);
            statusEl.textContent = total === 0
                ? "No matches found. Try clearing a filter or broadening your year range."
                : "Showing " + slice.length.toLocaleString() + " of " + total.toLocaleString() + " matching items";

            if (total === 0) {
                resultsEl.innerHTML = '<div class="nb-hub-empty"><p>No resources match all active constraints.</p></div>';
                if (moreBtn) moreBtn.hidden = true;
                return;
            }
            resultsEl.innerHTML = slice.map(renderCardHtml).join("");
            if (moreBtn) {
                var rem = total - slice.length;
                moreBtn.hidden = rem <= 0;
                if (rem > 0) moreBtn.textContent = "Load " + Math.min(rem, BATCH_SIZE) + " more (" + rem.toLocaleString() + " remaining)";
            }
        }

        function flashStatus(msg) {
            if (!statusEl) return;
            var prev = statusEl.textContent;
            statusEl.textContent = msg;
            setTimeout(function () { statusEl.textContent = prev; }, 2200);
        }

        scopeBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                state.scope = btn.getAttribute("data-exp-scope") || "all";
                syncControls();
                applyFilters(true);
            });
        });

        lensBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var next = btn.getAttribute("data-exp-lens") || "";
                state.lens = state.lens === next ? "" : next;
                if (state.lens === "license-risk") state.sort = "stars";
                if (state.lens === "rising") state.sort = "pushed";
                if (state.lens === "classics") state.sort = "newest";
                syncControls();
                applyFilters(true);
            });
        });

        horizonBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var hk = btn.getAttribute("data-exp-horizon") || "all";
                var curYr = (idxData && idxData.curYear) ? idxData.curYear : new Date().getFullYear();
                state.onlyUndated = false;
                if (hk === "all") {
                    state.y1 = "";
                    state.y2 = "";
                } else if (hk === "undated") {
                    state.y1 = "";
                    state.y2 = "";
                    state.onlyUndated = true;
                } else if (hk === "classic") {
                    state.y1 = "";
                    state.y2 = String(curYr - 6);
                } else if (hk === "0y") {
                    state.y1 = String(curYr);
                    state.y2 = String(curYr);
                } else {
                    var rm = hk.match(/^(\d+)y$/);
                    if (rm) {
                        state.y1 = String(curYr - parseInt(rm[1], 10));
                        state.y2 = String(curYr);
                    }
                }
                syncControls();
                applyFilters(true);
            });
        });

        ymodeBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var m = btn.getAttribute("data-exp-ymode") || "eff";
                state.ymode = (m === "pub" || m === "push") ? m : "eff";
                if (state.ymode === "pub") state.facets.delete("INCLUDE_PUSH");
                else state.facets.add("INCLUDE_PUSH");
                syncControls();
                applyFilters(true);
            });
        });

        facetBtns.forEach(function (btn) {
            btn.addEventListener("click", function () {
                var k = btn.getAttribute("data-exp-f");
                if (!k) return;
                if (state.facets.has(k)) state.facets.delete(k);
                else state.facets.add(k);
                if (k === "INCLUDE_PUSH") {
                    state.ymode = state.facets.has("INCLUDE_PUSH") ? "eff" : "pub";
                }
                syncControls();
                applyFilters(true);
            });
        });

        if (searchInput) {
            var timer = null;
            searchInput.addEventListener("input", function () {
                state.q = searchInput.value.trim();
                if (clearBtn) clearBtn.hidden = !state.q;
                clearTimeout(timer);
                timer = setTimeout(function () { applyFilters(true); }, 100);
            });
            searchInput.addEventListener("keydown", function (e) {
                if (e.key === "Escape" && searchInput.value) {
                    e.preventDefault();
                    searchInput.value = "";
                    state.q = "";
                    if (clearBtn) clearBtn.hidden = true;
                    applyFilters(true);
                }
            });
        }
        if (clearBtn) {
            clearBtn.addEventListener("click", function () {
                if (searchInput) { searchInput.value = ""; searchInput.focus(); }
                state.q = "";
                clearBtn.hidden = true;
                applyFilters(true);
            });
        }
        dslChips.forEach(function (chip) {
            chip.addEventListener("click", function () {
                var snip = (chip.getAttribute("data-dsl-insert") || "").trim();
                if (!snip || !searchInput) return;
                var cur = searchInput.value.trim();
                var parts = cur ? cur.split(/\s+/) : [];
                if (parts.indexOf(snip) === -1) parts.push(snip);
                searchInput.value = parts.join(" ");
                state.q = searchInput.value.trim();
                if (clearBtn) clearBtn.hidden = !state.q;
                var pop = root.querySelector("#nb-exp-dsl-pop");
                if (pop && typeof pop.hidePopover === "function") {
                    try { pop.hidePopover(); } catch (_) {}
                }
                applyFilters(true);
                searchInput.focus();
            });
        });
        if (dimSelect) {
            dimSelect.addEventListener("change", function () {
                state.dim = dimSelect.value || "all";
                if (idxData) populateCatSelect(idxData);
                applyFilters(true);
            });
        }
        if (catSelect) {
            catSelect.addEventListener("change", function () {
                state.cat = catSelect.value || "all";
                applyFilters(true);
            });
        }
        if (y1Input) {
            y1Input.addEventListener("input", function () {
                var raw = y1Input.value.trim();
                if (!raw || raw.length === 4) {
                    state.y1 = raw;
                    state.onlyUndated = false;
                    syncControls();
                    applyFilters(true);
                }
            });
        }
        if (y2Input) {
            y2Input.addEventListener("input", function () {
                var raw = y2Input.value.trim();
                if (!raw || raw.length === 4) {
                    state.y2 = raw;
                    state.onlyUndated = false;
                    syncControls();
                    applyFilters(true);
                }
            });
        }
        if (sortSelect) {
            sortSelect.addEventListener("change", function () {
                state.sort = sortSelect.value || "impact";
                applyFilters(true);
            });
        }
        if (moreBtn) {
            moreBtn.addEventListener("click", function () {
                shownLimit += BATCH_SIZE;
                renderResults();
            });
        }
        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                state.scope = "all";
                state.lens = "";
                state.dim = "all";
                state.cat = "all";
                state.y1 = "";
                state.y2 = "";
                state.ymode = "eff";
                state.onlyUndated = false;
                state.sort = "impact";
                state.q = "";
                state.facets = new Set(["INCLUDE_PUSH"]);
                if (idxData) populateCatSelect(idxData);
                syncControls();
                applyFilters(true);
            });
        }
        if (shareBtn) {
            shareBtn.addEventListener("click", function () {
                syncUrl();
                if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
                    navigator.clipboard.writeText(window.location.href).then(
                        function () { flashStatus("Shareable link copied!"); },
                        function () { flashStatus("Copy failed — copy the address bar URL."); }
                    );
                } else {
                    flashStatus("Copy failed — copy the address bar URL.");
                }
            });
        }
        if (copyMdBtn) {
            copyMdBtn.addEventListener("click", function () {
                var md = toMarkdownList(lastMatches);
                if (!md) { flashStatus("Nothing to copy."); return; }
                if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
                    navigator.clipboard.writeText(md).then(
                        function () { flashStatus("Copied top " + Math.min(100, lastMatches.length) + " items as Markdown!"); },
                        function () { flashStatus("Copy failed — browser denied clipboard access."); }
                    );
                } else {
                    flashStatus("Copy failed — browser denied clipboard access.");
                }
            });
        }
        if (dlCsvBtn) {
            dlCsvBtn.addEventListener("click", function () {
                triggerDownload("nubenetes-explore.csv", toCsv(lastMatches), "text/csv;charset=utf-8");
                flashStatus("Exported " + lastMatches.length.toLocaleString() + " rows to CSV.");
            });
        }
        if (dlJsonBtn) {
            dlJsonBtn.addEventListener("click", function () {
                var out = lastMatches.map(function (it) {
                    return {
                        kind: it.kind,
                        title: it.title,
                        url: it.url.indexOf("/") === 0 ? "https://nubenetes.com" + it.url : it.url,
                        dimension: it.dimension,
                        category: it.catSlug,
                        published_year: it.publishedYear || null,
                        pushed_at: it.pushedYM || null,
                        added_at: it.addedYM || null,
                        impact_stars: it.impactStars,
                        gh_stars: it.ghStars >= 0 ? it.ghStars : null,
                        license: it.license || null,
                        license_kind: it.licenseKind || null,
                        cncf_status: it.cncfStatus || null,
                        archived: Boolean(it.isArchived),
                        summary: it.summary
                    };
                });
                triggerDownload("nubenetes-explore.json", JSON.stringify(out, null, 2) + "\n", "application/json;charset=utf-8");
                flashStatus("Exported " + lastMatches.length.toLocaleString() + " items to JSON.");
            });
        }

        hydrateFromUrl();
        syncControls();
        initMcpDialog(root);
        registerWebMcpTools();

        loadExploreIndex().then(function (data) {
            idxData = data;
            populateSelects(data);
            syncControls();
            applyFilters(false);
        }).catch(function (err) {
            if (statusEl) statusEl.textContent = "Failed to load /api/explore-index.json (" + (err && err.message ? err.message : "offline") + ").";
        });
    }

    var __copyTimers = typeof WeakMap === "function" ? new WeakMap() : null;
    var __lastCopyMsg = "";
    var __copyBound = false;

    function legacyCopyText(text) {
        try {
            var prevFocus = document.activeElement;
            var field = document.createElement("textarea");
            field.value = text;
            field.setAttribute("readonly", "");
            field.style.cssText = "position:fixed;inset-block-start:0;opacity:0";
            if (!document.body || typeof document.body.appendChild !== "function") return false;
            document.body.appendChild(field);
            if (typeof field.select === "function") field.select();
            var ok = typeof document.execCommand === "function" ? Boolean(document.execCommand("copy")) : false;
            if (field.parentNode) field.parentNode.removeChild(field);
            if (prevFocus && typeof prevFocus.focus === "function") prevFocus.focus({ preventScroll: true });
            return ok;
        } catch (_) {
            return false;
        }
    }

    function reportCopyResult(button, ok) {
        if (!button) return;
        var tip = button.nextElementSibling;
        if (__copyTimers && __copyTimers.has(button)) {
            clearTimeout(__copyTimers.get(button));
        }
        button.removeAttribute("data-copied");
        button.removeAttribute("data-failed");
        var message = ok ? "Copied" : "Copy failed";
        if (message === __lastCopyMsg) message += "\u00A0";
        __lastCopyMsg = message;
        if (tip) tip.textContent = "";
        void button.offsetWidth;
        button.setAttribute(ok ? "data-copied" : "data-failed", "");
        var writeTip = function () { if (tip) tip.textContent = message; };
        if (typeof window.requestAnimationFrame === "function") window.requestAnimationFrame(writeTip);
        else writeTip();
        var tid = setTimeout(function () {
            button.removeAttribute("data-copied");
            button.removeAttribute("data-failed");
            if (tip) tip.textContent = "";
        }, 2000);
        if (__copyTimers) __copyTimers.set(button, tid);
    }

    function executeCopy(button, target) {
        if (!target) return;
        var text = (target.matches && target.matches("input, textarea"))
            ? String(target.value || "")
            : String(target.innerText !== undefined ? target.innerText : (target.textContent || "")).trim();
        if (!text) return;
        var failOrLegacy = function () {
            if (legacyCopyText(text)) reportCopyResult(button, true);
            else reportCopyResult(button, false);
        };
        if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
            navigator.clipboard.writeText(text).then(
                function () { reportCopyResult(button, true); },
                failOrLegacy
            );
        } else {
            failOrLegacy();
        }
    }

    function bindGlobalCopyHandlers() {
        if (__copyBound) return;
        __copyBound = true;
        if ("CommandEvent" in window) {
            document.addEventListener("command", function (event) {
                if (event && event.command === "--copy" && event.source && event.target) {
                    executeCopy(event.source, event.target);
                }
            }, true);
        } else {
            document.addEventListener("click", function (event) {
                if (event.defaultPrevented) return;
                var btn = event.target && typeof event.target.closest === "function"
                    ? event.target.closest('button[command="--copy"]')
                    : null;
                if (!btn) return;
                var target = document.getElementById(btn.getAttribute("commandfor"));
                if (target) executeCopy(btn, target);
            });
        }
    }

    function initMcpDialog(root) {
        bindGlobalCopyHandlers();
        var dialog = root.querySelector("#nb-mcp-dialog");
        if (!dialog || dialog.dataset.mcpBound === "1") return;
        dialog.dataset.mcpBound = "1";

        var openModalSafe = function () {
            if (dialog.open) return;
            if (typeof dialog.showModal === "function") dialog.showModal();
            else dialog.setAttribute("open", "");
        };
        var closeModalSafe = function () {
            if (typeof dialog.close === "function") dialog.close();
            else dialog.removeAttribute("open");
        };

        // Invoker Commands fallback for browsers without commandForElement
        var hasCmdApi = typeof HTMLButtonElement !== "undefined"
            && HTMLButtonElement.prototype
            && ("commandForElement" in HTMLButtonElement.prototype);
        if (!hasCmdApi) {
            var openBtn = root.querySelector("#nb-exp-mcp-btn");
            if (openBtn) openBtn.addEventListener("click", openModalSafe);
            var closeBtn = dialog.querySelector(".nb-mcp-dialog__close");
            if (closeBtn) closeBtn.addEventListener("click", closeModalSafe);
        }

        // Mandatory light-dismiss fallback when <dialog closedby="any"> is unsupported (e.g. Safari)
        var hasClosedBy = typeof HTMLDialogElement !== "undefined"
            && HTMLDialogElement.prototype
            && ("closedBy" in HTMLDialogElement.prototype);
        if (!hasClosedBy) {
            var pressedOutside = false;
            var isOutside = function (e) {
                if (typeof dialog.getBoundingClientRect !== "function") return false;
                var r = dialog.getBoundingClientRect();
                return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
            };
            dialog.addEventListener("pointerdown", function (e) { pressedOutside = isOutside(e); });
            dialog.addEventListener("pointerup", function (e) {
                if (pressedOutside && isOutside(e)) closeModalSafe();
                pressedOutside = false;
            });
            dialog.addEventListener("click", function (e) {
                if (e.target === dialog && isOutside(e)) closeModalSafe();
            });
        }

        // Accessible tabs (selection follows focus + hidden="until-found" + beforematch sync)
        var tabs = Array.from(dialog.querySelectorAll('[role="tab"]'));
        var panels = Array.from(dialog.querySelectorAll('[role="tabpanel"]'));
        function selectTab(selectedTab, moveFocus) {
            if (!selectedTab) return;
            var targetId = selectedTab.getAttribute("id") || "";
            tabs.forEach(function (t) {
                var active = t === selectedTab;
                t.setAttribute("aria-selected", String(active));
                if (typeof t.toggleAttribute === "function") t.toggleAttribute("focusgroupstart", active);
                else if (active) t.setAttribute("focusgroupstart", "");
                else t.removeAttribute("focusgroupstart");
            });
            panels.forEach(function (p) {
                var match = p.getAttribute("aria-labelledby") === targetId;
                if (match) {
                    p.hidden = false;
                    p.removeAttribute("hidden");
                } else {
                    p.setAttribute("hidden", "until-found");
                    p.hidden = "until-found";
                }
            });
            if (typeof selectedTab.scrollIntoView === "function") {
                try { selectedTab.scrollIntoView({ block: "nearest", inline: "nearest" }); } catch (_) {}
            }
            if (moveFocus && typeof selectedTab.focus === "function") selectedTab.focus();
        }
        tabs.forEach(function (t, i) {
            t.addEventListener("click", function () { selectTab(t, false); });
            t.addEventListener("keydown", function (e) {
                var next = -1;
                if (e.key === "ArrowRight") next = (i + 1) % tabs.length;
                else if (e.key === "ArrowLeft") next = (i - 1 + tabs.length) % tabs.length;
                else if (e.key === "Home") next = 0;
                else if (e.key === "End") next = tabs.length - 1;
                if (next >= 0) {
                    e.preventDefault();
                    selectTab(tabs[next], true);
                }
            });
        });
        panels.forEach(function (p) {
            p.addEventListener("beforematch", function () {
                var labelId = p.getAttribute("aria-labelledby") || "";
                var matchTab = tabs.find(function (t) { return (t.getAttribute("id") || "") === labelId; });
                if (matchTab) selectTab(matchTab, false);
            });
        });

        // Live health & tool-list probe
        var pingBtn = dialog.querySelector("#nb-mcp-ping-btn");
        var pingOut = dialog.querySelector("#nb-mcp-ping-out");
        if (pingBtn && pingOut) {
            bindMcpPingButton(pingBtn, pingOut, dialog.getAttribute("data-mcp-url") || "");
        }

        // Auto-open via #connect-mcp hash or ?mcp=1 query parameter
        var checkAutoOpen = function () {
            try {
                var qs = new URLSearchParams(window.location.search);
                if (window.location.hash === "#connect-mcp" || qs.get("mcp") === "1") {
                    openModalSafe();
                }
            } catch (_) {}
        };
        checkAutoOpen();
        window.addEventListener("hashchange", checkAutoOpen);
    }

    var __webMcpRegistered = false;
    function registerWebMcpTools() {
        if (__webMcpRegistered) return;
        try {
            var mc = navigator && navigator.modelContext;
            if (!mc || typeof mc.registerTool !== "function") return;
            __webMcpRegistered = true;
            mc.registerTool({
                name: "search_nubenetes_explorer",
                description: "Search curated Nubenetes V2 Cloud Native, Kubernetes, AI/MCP, and DevOps resources by keyword, year horizon, and license.",
                inputSchema: {
                    type: "object",
                    properties: {
                        query: { type: "string" },
                        last_years: { type: "number" },
                        license_kind: { type: "string", enum: ["any", "permissive", "restrictive", "copyleft"] }
                    }
                },
                execute: function (args) {
                    return loadExploreIndex().then(function (data) {
                        var a = args || {};
                        var q = String(a.query || "").toLowerCase();
                        var minY = a.last_years !== undefined ? (data.curYear - Number(a.last_years)) : 0;
                        var lic = String(a.license_kind || "any").toLowerCase();
                        var hits = data.resources.filter(function (it) {
                            if (minY > 0 && it.effectiveYear < minY) return false;
                            if (lic !== "any" && it.licenseKind !== lic) return false;
                            if (q && it.text.indexOf(q) === -1) return false;
                            return true;
                        }).slice(0, 15).map(function (it) {
                            return {
                                title: it.title,
                                url: it.url,
                                category: it.catSlug,
                                published_year: it.publishedYear || null,
                                pushed_at: it.pushedYM || null,
                                license: it.license || null,
                                cncf_status: it.cncfStatus || null
                            };
                        });
                        return { content: [{ type: "text", text: JSON.stringify(hits, null, 2) }] };
                    });
                }
            });
        } catch (_) {}
    }

    if (typeof window.document$ !== "undefined" && typeof window.document$.subscribe === "function") {
        window.document$.subscribe(initExploreApp);
    } else {
        document.addEventListener("DOMContentLoaded", initExploreApp);
    }
})();

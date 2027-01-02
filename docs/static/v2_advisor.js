// Nubenetes V2 — AI Architect Advisor (Progressive Hybrid Option A + C)
// Layer 1: Zero-cost client-side hybrid retrieval over /api/advisor-index.json +
//          partitioned /api/categories/{slug}.json, deterministic Architect Guardrails,
//          multilingual query detection (English default, understands any language),
//          consultative synthesis, optional BYOK / Chrome Prompt API, and 1-click
//          grounded prompt handoff to ChatGPT, Claude, Gemini, or Perplexity.
// Layer 2: Optional Cloudflare Worker SSE streaming proxy enforcing an atomic
//          Durable Object <= EUR 3.00/month hard FinOps ceiling, with graceful
//          degradation back to Layer 1 whenever offline or budget-capped.

(function () {
    "use strict";

    var PERMISSIVE_LICENSES = [
        "apache-2.0", "mit", "bsd-2-clause", "bsd-3-clause",
        "isc", "mpl-2.0", "cc-by-4.0", "unlicense", "0bsd"
    ];

    var NON_CATEGORY_SLUGS = {
        "": true,
        "index": true,
        "explore": true,
        "blueprints": true,
        "topic-map": true,
        "tags": true,
        "about": true,
        "methodology": true,
        "videos": true,
        "tech-digest": true,
        "industry-digest": true,
        "other-awesome-lists": true
    };

    var QUERY_STOPWORDS = {
        "the": true, "and": true, "for": true, "with": true, "that": true,
        "this": true, "from": true, "are": true, "what": true, "which": true,
        "when": true, "where": true, "who": true, "why": true, "how": true,
        "can": true, "should": true, "would": true, "could": true, "need": true,
        "want": true, "use": true, "using": true, "used": true, "best": true,
        "top": true, "good": true, "recommend": true, "recommended": true,
        "compare": true, "versus": true, "vs": true, "between": true,
        "que": true, "cual": true, "cuales": true, "como": true, "para": true,
        "con": true, "sin": true, "sobre": true, "entre": true, "una": true,
        "uno": true, "unos": true, "unas": true, "los": true, "las": true,
        "del": true, "por": true, "más": true, "mas": true, "mejor": true,
        "mejores": true, "recomienda": true, "recomiendas": true, "necesito": true,
        "quiero": true, "herramienta": true, "herramientas": true, "solucion": true,
        "solución": true, "puedo": true, "usar": true, "stack": true,
        "pour": true, "dans": true, "avec": true, "quel": true, "quelle": true,
        "und": true, "der": true, "die": true, "das": true, "für": true, "mit": true,
        "was": true, "wie": true, "ein": true, "eine": true
    };

    var LANG_LABELS = {
        en: {
            primary: "Primary Recommendation",
            alts: "Key Alternatives and Trade-offs",
            bp: "Recommended Architecture Blueprint",
            videos: "Companion Video Courses",
            refs: "Verified Nubenetes V2 References",
            why: "Why it stands out",
            noMatch: "No references matched all active guardrail filters. Try relaxing CNCF Only or Permissive FOSS.",
            capFallback: "High demand right now — showing verified instant architectural synthesis.",
            offlineFallback: "Edge AI unavailable — showing verified instant architectural synthesis.",
            exploreMore: "Explore full V2 hub:",
            archiveNote: "Need niche/historical tools?",
            v1Label: "Open V1 Exhaustive Archive",
            copyPrompt: "Copy Grounded Prompt",
            copyAnswer: "Copy Answer",
            copyCode: "Copy",
            copyFailed: "Copy failed",
            jumpLatest: "Latest",
            copied: "Copied!",
            shareQ: "Share Question",
            linkCopied: "Link Copied!",
            stopped: "Generation stopped.",
            followUp: "Refine this recommendation:"
        },
        es: {
            primary: "Recomendación principal",
            alts: "Alternativas clave y trade-offs",
            bp: "Blueprint de arquitectura recomendado",
            videos: "Cursos y playlists recomendadas",
            refs: "Referencias verificadas de Nubenetes V2",
            why: "Por qué destaca",
            noMatch: "Ninguna referencia cumple todos los filtros activos. Prueba a desactivar 'CNCF Only' o 'Permissive FOSS'.",
            capFallback: "Alta demanda en este momento — mostrando síntesis arquitectónica instantánea verificada.",
            offlineFallback: "Edge AI no disponible — mostrando síntesis arquitectónica instantánea verificada.",
            exploreMore: "Explorar hub V2 completo:",
            archiveNote: "¿Buscas herramientas de nicho o históricas?",
            v1Label: "Abrir archivo exhaustivo V1",
            copyPrompt: "Copiar prompt con contexto",
            copyAnswer: "Copiar respuesta",
            copyCode: "Copiar",
            copyFailed: "Error al copiar",
            jumpLatest: "Ir al final",
            copied: "¡Copiado!",
            shareQ: "Compartir pregunta",
            linkCopied: "¡Enlace copiado!",
            stopped: "Generación detenida.",
            followUp: "Afinar esta recomendación:"
        },
        fr: {
            primary: "Recommandation principale",
            alts: "Alternatives clés et compromis",
            bp: "Blueprint d'architecture recommandé",
            videos: "Cours vidéo associés",
            refs: "Références Nubenetes V2 vérifiées",
            why: "Pourquoi ce choix",
            noMatch: "Aucune référence ne correspond aux filtres actifs. Essayez de relâcher 'CNCF Only' ou 'Permissive FOSS'.",
            capFallback: "Forte affluence — affichage de la synthèse architecturale locale vérifiée.",
            offlineFallback: "Edge AI indisponible — affichage de la synthèse locale vérifiée.",
            exploreMore: "Explorer la catégorie V2 :",
            archiveNote: "Besoin d'outils historiques ou de niche ?",
            v1Label: "Ouvrir l'archive V1",
            copyPrompt: "Copier le prompt enrichi",
            copyAnswer: "Copier la réponse",
            copyCode: "Copier",
            copyFailed: "Échec",
            jumpLatest: "Dernier",
            copied: "Copié !",
            shareQ: "Partager la question",
            linkCopied: "Lien copié !",
            stopped: "Génération arrêtée.",
            followUp: "Affiner cette recommandation :"
        },
        de: {
            primary: "Hauptempfehlung",
            alts: "Wichtige Alternativen und Trade-offs",
            bp: "Empfohlener Architektur-Blueprint",
            videos: "Begleitende Videokurse",
            refs: "Verifizierte Nubenetes V2 Referenzen",
            why: "Warum diese Option",
            noMatch: "Keine Referenzen entsprechen allen aktiven Filtern. Deaktiviere ggf. 'CNCF Only' oder 'Permissive FOSS'.",
            capFallback: "Hohe Auslastung — verifizierte lokale Architektur-Synthese wird angezeigt.",
            offlineFallback: "Edge AI nicht erreichbar — verifizierte lokale Synthese wird angezeigt.",
            exploreMore: "Vollständigen V2-Hub öffnen:",
            archiveNote: "Nischen- oder historische Tools gesucht?",
            v1Label: "V1-Archiv öffnen",
            copyPrompt: "Prompt mit Kontext kopieren",
            copyAnswer: "Antwort kopieren",
            copyCode: "Kopieren",
            copyFailed: "Fehler",
            jumpLatest: "Nach unten",
            copied: "Kopiert!",
            shareQ: "Frage teilen",
            linkCopied: "Link kopiert!",
            stopped: "Generierung gestoppt.",
            followUp: "Empfehlung verfeinern:"
        },
        pt: {
            primary: "Recomendação principal",
            alts: "Alternativas e trade-offs",
            bp: "Blueprint de arquitetura recomendado",
            videos: "Cursos em vídeo relacionados",
            refs: "Referências verificadas Nubenetes V2",
            why: "Por que se destaca",
            noMatch: "Nenhuma referência corresponde aos filtros ativos. Experimente relaxar 'CNCF Only' ou 'Permissive FOSS'.",
            capFallback: "Alta demanda no momento — exibindo síntese arquitetural instantânea verificada.",
            offlineFallback: "Edge AI indisponível — exibindo síntese instantânea verificada.",
            exploreMore: "Explorar categoria V2:",
            archiveNote: "Precisa de ferramentas históricas ou de nicho?",
            v1Label: "Abrir arquivo V1",
            copyPrompt: "Copiar prompt com contexto",
            copyAnswer: "Copiar resposta",
            copyCode: "Copiar",
            copyFailed: "Falhou",
            jumpLatest: "Ir ao final",
            copied: "Copiado!",
            shareQ: "Compartilhar pergunta",
            linkCopied: "Link copiado!",
            stopped: "Geração interrompida.",
            followUp: "Refinar recomendação:"
        }
    };

    var STARTER_PROMPTS = [
        "Compare Cilium vs Calico vs Istio Ambient for production Kubernetes",
        "Recommend an open-source MCP and RAG stack for enterprise AI agents",
        "¿Qué solución open source recomiendas para salir de VMware en Europa?",
        "Best Apache-2.0 observability stack (OpenTelemetry, Prometheus, Grafana)"
    ];

    var state = {
        index: null,
        indexPromise: null,
        catCache: new Map(),
        history: [],
        turns: [],
        filters: {
            boostPage: true,
            prodOnly: false,
            fossOnly: false,
            cncfOnly: false,
            freshOnly: false
        },
        pageSlug: "",
        lastQuery: "",
        lastContext: null,
        busy: false,
        expanded: false,
        customWidth: 0,
        autoScroll: true,
        dialog: null,
        els: {},
        abortCtrl: null
    };

    var SESSION_KEY = "nb_advisor_session_v1";
    var copyTimers = (typeof WeakMap === "function") ? new WeakMap() : null;
    var lastCopyAnnouncement = "";

    function safeSessionGet(key) {
        try {
            if (typeof window !== "undefined" && window.sessionStorage) {
                return (window.sessionStorage.getItem(key) || "").trim();
            }
        } catch (_) {}
        return "";
    }

    function safeSessionSet(key, val) {
        try {
            if (typeof window !== "undefined" && window.sessionStorage) {
                if (val) window.sessionStorage.setItem(key, val);
                else window.sessionStorage.removeItem(key);
            }
        } catch (_) {}
    }

    function legacyCopyText(text) {
        try {
            if (typeof document === "undefined" || typeof document.execCommand !== "function" || !document.body) {
                return false;
            }
            var prev = document.activeElement;
            var ta = document.createElement("textarea");
            ta.value = text;
            ta.setAttribute("readonly", "");
            ta.style.position = "fixed";
            ta.style.insetBlockStart = "0";
            ta.style.opacity = "0";
            document.body.appendChild(ta);
            ta.select();
            var ok = false;
            try {
                ok = document.execCommand("copy");
            } finally {
                if (ta.parentNode) ta.parentNode.removeChild(ta);
                if (prev && typeof prev.focus === "function") {
                    try { prev.focus({ preventScroll: true }); } catch (_) {}
                }
            }
            return ok;
        } catch (_) {
            return false;
        }
    }

    function reportCopyStatus(btn, tipEl, ok, copiedMsg, failedMsg) {
        if (copyTimers) {
            var prevT = copyTimers.get(btn);
            if (prevT) clearTimeout(prevT);
        }
        btn.removeAttribute("data-copied");
        btn.removeAttribute("data-failed");
        var msg = ok ? (copiedMsg || "Copied!") : (failedMsg || "Copy failed");
        if (msg === lastCopyAnnouncement) msg += "\u00A0";
        lastCopyAnnouncement = msg;
        btn.setAttribute(ok ? "data-copied" : "data-failed", "");
        if (tipEl) tipEl.textContent = msg;
        var tid = setTimeout(function () {
            btn.removeAttribute("data-copied");
            btn.removeAttribute("data-failed");
            if (tipEl) tipEl.textContent = "";
        }, 1800);
        if (copyTimers) copyTimers.set(btn, tid);
    }

    function copyWithStatus(btn, tipEl, text, copiedMsg, failedMsg) {
        var str = String(text || "");
        if (!str) return;
        if (typeof navigator !== "undefined" && navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
            navigator.clipboard.writeText(str).then(function () {
                reportCopyStatus(btn, tipEl, true, copiedMsg, failedMsg);
            }).catch(function () {
                reportCopyStatus(btn, tipEl, legacyCopyText(str), copiedMsg, failedMsg);
            });
        } else {
            reportCopyStatus(btn, tipEl, legacyCopyText(str), copiedMsg, failedMsg);
        }
    }

    function announceLive(msg) {
        if (!state.els.liveRegion) return;
        state.els.liveRegion.textContent = "";
        setTimeout(function () {
            if (state.els.liveRegion) state.els.liveRegion.textContent = String(msg || "");
        }, 20);
    }

    function isCoarseOrMobileViewport() {
        try {
            if (typeof window !== "undefined" && window.matchMedia) {
                if (window.matchMedia("(pointer: coarse)").matches) return true;
                if (window.matchMedia("(max-width: 48em)").matches) return true;
            }
        } catch (_) {}
        return false;
    }

    function syncMobileVisualViewport() {
        if (!state.dialog || !state.dialog.style) return;
        try {
            if (!state.dialog.open || typeof window === "undefined" || window.innerWidth > 768 || !window.visualViewport) {
                state.dialog.style.removeProperty("--nb-advisor-vvh");
                state.dialog.style.removeProperty("top");
                return;
            }
            var vv = window.visualViewport;
            if (vv.height > 120) {
                state.dialog.style.setProperty("--nb-advisor-vvh", Math.round(vv.height) + "px");
                state.dialog.style.top = Math.max(0, Math.round(vv.offsetTop || 0)) + "px";
            }
        } catch (_) {}
    }

    function clampPanelWidth(px) {
        var vw = (typeof window !== "undefined" && window.innerWidth) ? window.innerWidth : 1280;
        var maxW = Math.max(480, Math.floor(vw * 0.92));
        var minW = Math.min(560, maxW);
        return Math.max(minW, Math.min(maxW, Math.round(Number(px) || 736)));
    }

    function applyPanelWidth(px, persist) {
        if (!state.dialog) return;
        if (!px) {
            state.customWidth = 0;
            if (state.dialog.style && typeof state.dialog.style.removeProperty === "function") {
                state.dialog.style.removeProperty("--nb-advisor-w");
            }
            if (persist) safeStorageSet("nb_advisor_width", "");
            return;
        }
        var clamped = clampPanelWidth(px);
        state.customWidth = clamped;
        if (state.dialog.style && typeof state.dialog.style.setProperty === "function") {
            state.dialog.style.setProperty("--nb-advisor-w", clamped + "px");
        }
        if (persist) safeStorageSet("nb_advisor_width", String(clamped));
    }

    function setExpandedMode(expanded, announce) {
        state.expanded = Boolean(expanded);
        if (state.dialog && state.dialog.classList) {
            state.dialog.classList.toggle("is-expanded", state.expanded);
        }
        if (state.els.expandBtn) {
            state.els.expandBtn.setAttribute("aria-pressed", state.expanded ? "true" : "false");
            state.els.expandBtn.textContent = state.expanded ? "⤡ Dock" : "⤢ Studio";
            state.els.expandBtn.setAttribute(
                "aria-label",
                state.expanded ? "Dock AI Architect panel to the right" : "Expand AI Architect into 2-column Studio view"
            );
        }
        safeStorageSet("nb_advisor_expanded", state.expanded ? "1" : "0");
        if (announce) {
            announceLive(state.expanded ? "Expanded to 2-column Studio view." : "Docked to side panel view.");
        }
    }

    function toggleExpanded() {
        setExpandedMode(!state.expanded, true);
    }

    function isNearBottom(el) {
        if (!el) return true;
        return (el.scrollHeight - el.scrollTop - el.clientHeight) <= 72;
    }

    function scrollMessagesIfAllowed(force) {
        var el = state.els.messages;
        if (!el) return;
        if (force || state.autoScroll) {
            el.scrollTop = el.scrollHeight;
            state.autoScroll = true;
            if (state.els.scrollBtn) state.els.scrollBtn.hidden = true;
        } else if (state.els.scrollBtn) {
            state.els.scrollBtn.hidden = false;
        }
    }

    function compactContextForSession(ctx) {
        if (!ctx) return { lang: "en", blueprints: [], candidates: [], videos: [], categories: [], clarifiers: [] };
        return {
            lang: ctx.lang || "en",
            blueprints: (ctx.blueprints || []).slice(0, 2),
            candidates: (ctx.candidates || []).slice(0, 5),
            videos: (ctx.videos || []).slice(0, 2),
            categories: (ctx.categories || []).slice(0, 2).map(function (c) {
                return { slug: c.slug, title: c.title, url: c.url, v1: c.v1 };
            }),
            clarifiers: (ctx.clarifiers || []).slice(0, 4)
        };
    }

    function persistSession() {
        try {
            var payload = {
                turns: state.turns.slice(-8),
                history: state.history.slice(-16),
                lastQuery: state.lastQuery || "",
                lastContext: state.lastContext ? {
                    prevQuery: state.lastContext.prevQuery || "",
                    prevCandidates: (state.lastContext.prevCandidates || []).slice(0, 4)
                } : null,
                filters: state.filters
            };
            safeSessionSet(SESSION_KEY, JSON.stringify(payload));
        } catch (_) {}
    }

    function readMeta(name, fallback) {
        try {
            var el = document.querySelector('meta[name="' + name + '"]');
            var val = el ? (el.getAttribute("content") || "").trim() : "";
            return val || fallback;
        } catch (_) {
            return fallback;
        }
    }

    function safeStorageGet(key) {
        try {
            if (typeof window !== "undefined" && window.localStorage) {
                return (window.localStorage.getItem(key) || "").trim();
            }
        } catch (_) {}
        return "";
    }

    function safeStorageSet(key, val) {
        try {
            if (typeof window !== "undefined" && window.localStorage) {
                if (val) window.localStorage.setItem(key, val);
                else window.localStorage.removeItem(key);
            }
        } catch (_) {}
    }

    function getConfiguredEndpoint() {
        safeStorageSet("nb_advisor_endpoint", "");
        var meta = readMeta("nb-advisor-endpoint", "");
        if (meta && isSafeUrl(meta)) return meta;
        return "";
    }

    function resolveActiveMode() {
        if (getByokKey()) return "byok";
        if (getConfiguredEndpoint()) return "edge";
        return "local";
    }

    function getMaxMonthlyEur() {
        var raw = readMeta("nb-advisor-max-eur", "3.00");
        var n = parseFloat(raw);
        if (!Number.isFinite(n) || n <= 0) return "3.00";
        return Math.min(n, 3.0).toFixed(2);
    }

    function getByokKey() {
        return safeStorageGet("nb_advisor_byok");
    }

    function isSafeUrl(raw) {
        if (!raw || typeof raw !== "string") return false;
        var s = raw.trim();
        if (!s) return false;
        if (s.startsWith("/") && !s.startsWith("//")) return true;
        if (s.startsWith("https://")) return true;
        if (s.startsWith("http://localhost:") || s.startsWith("http://127.0.0.1:")) return true;
        return false;
    }

    function isExternalSafeUrl(raw) {
        if (!raw || typeof raw !== "string") return false;
        var s = raw.trim();
        return s.startsWith("https://");
    }

    function detectPageSlug() {
        try {
            var p = String((window.location && window.location.pathname) || "/");
            var clean = p.replace(new RegExp("^/+|/+$", "g"), "");
            if (!clean || clean.indexOf("/") !== -1) return "";
            if (NON_CATEGORY_SLUGS[clean]) return "";
            return clean;
        } catch (_) {
            return "";
        }
    }

    function stripDiacritics(str) {
        var s = String(str || "").toLowerCase();
        try {
            if (typeof s.normalize === "function") {
                return s.normalize("NFD").replace(new RegExp("[\\u0300-\\u036f]", "g"), "");
            }
        } catch (_) {}
        return s;
    }

    function tokenize(text) {
        var raw = stripDiacritics(text);
        var matches = raw.match(new RegExp("[a-z0-9][a-z0-9+#.-]{1,28}", "g")) || [];
        var out = [];
        var seen = {};
        for (var i = 0; i < matches.length; i += 1) {
            var tok = matches[i].replace(new RegExp("^[.-]+|[.-]+$", "g"), "");
            if (tok.length < 2 || QUERY_STOPWORDS[tok] || seen[tok]) continue;
            seen[tok] = true;
            out.push(tok);
        }
        return out;
    }

    function detectQueryLanguage(text) {
        var raw = String(text || "");
        var lower = raw.toLowerCase();
        var norm = stripDiacritics(lower);

        var esScore = 0;
        var frScore = 0;
        var deScore = 0;
        var ptScore = 0;

        if (new RegExp("[¿¡ñ]").test(lower)) esScore += 3;
        if (new RegExp("[ßäöü]").test(lower)) deScore += 3;
        if (new RegExp("[çœ]").test(lower)) frScore += 2;
        if (new RegExp("[ãõ]").test(lower)) ptScore += 3;

        var esWords = [
            "que", "cual", "cuales", "como", "recomienda", "recomiendas", "mejor", "mejores",
            "necesito", "quiero", "para", "herramienta", "herramientas", "comparar", "diferencia",
            "salir", "migrar", "nube", "soberana", "europa", "seguridad", "costes", "costos",
            "ahorro", "observabilidad", "monitorizacion", "despliegue", "agentes", "cursos",
            "aprender", "almacenamiento", "redes", "malla", "bases", "datos", "usar", "puedo"
        ];
        var frWords = [
            "quel", "quelle", "quels", "comment", "recommandez", "recommande", "meilleur",
            "meilleure", "securite", "souverain", "reseau", "pour", "avec", "dans", "outils",
            "comparer", "besoin", "migrer", "deploiement", "couts"
        ];
        var deWords = [
            "welche", "welcher", "welches", "empfiehlst", "empfehlung", "beste", "besten",
            "sicherheit", "uberwachung", "kosten", "souveran", "fur", "mit", "oder", "und",
            "vergleichen", "brauche", "werkzeuge"
        ];
        var ptWords = [
            "qual", "quais", "recomenda", "melhor", "melhores", "preciso", "quero",
            "ferramenta", "ferramentas", "seguranca", "custos", "nuvem", "soberana", "migrar",
            "comparar", "observabilidade"
        ];

        var parts = norm.split(new RegExp("[^a-z0-9]+")).filter(Boolean);
        for (var i = 0; i < parts.length; i += 1) {
            var w = parts[i];
            if (esWords.indexOf(w) !== -1) esScore += 1;
            if (frWords.indexOf(w) !== -1) frScore += 1;
            if (deWords.indexOf(w) !== -1) deScore += 1;
            if (ptWords.indexOf(w) !== -1) ptScore += 1;
        }

        if (esScore >= 2 && esScore >= frScore && esScore >= deScore && esScore >= ptScore) return "es";
        if (deScore >= 2 && deScore >= frScore && deScore >= ptScore) return "de";
        if (frScore >= 2 && frScore >= ptScore) return "fr";
        if (ptScore >= 2) return "pt";
        return "en";
    }

    function formatGhStars(n) {
        var num = Number(n);
        if (!Number.isFinite(num) || num <= 0) return "";
        if (num >= 1000) return (num / 1000).toFixed(num >= 10000 ? 0 : 1) + "k";
        return String(num);
    }

    function isPermissiveLicense(item) {
        if (!item) return false;
        if (item.cncf_status) return true;
        var lic = String(item.gh_license || "").trim().toLowerCase();
        if (!lic) return false;
        for (var i = 0; i < PERMISSIVE_LICENSES.length; i += 1) {
            if (lic === PERMISSIVE_LICENSES[i] || lic.indexOf(PERMISSIVE_LICENSES[i]) === 0) return true;
        }
        return false;
    }

    function isProductionReady(item) {
        if (!item) return false;
        var stars = Number(item.stars || 0);
        if (stars >= 4) return true;
        var tags = Array.isArray(item.tags) ? item.tags : [];
        for (var i = 0; i < tags.length; i += 1) {
            var t = String(tags[i] || "").toUpperCase();
            if (t.indexOf("DE FACTO STANDARD") !== -1 || t.indexOf("ENTERPRISE-STABLE") !== -1) return true;
        }
        return false;
    }

    function isFreshResource(item) {
        var minYr = new Date().getFullYear() - 2;
        var yr = parseInt(String((item && item.year) || ""), 10);
        var pushYr = parseInt(String((item && item.pushed_at) || "").slice(0, 4), 10);
        return (Number.isFinite(yr) && yr >= minYr) || (Number.isFinite(pushYr) && pushYr >= minYr);
    }

    function extractQueryYearBounds(rawQuery) {
        var norm = stripDiacritics(rawQuery || "");
        var curY = new Date().getFullYear();
        if (!norm) return null;
        var mRange = norm.match(/\b(?:entre|between|from|de)\s+(20\d{2})\s+(?:y|and|to|a)\s+(20\d{2})\b/);
        if (!mRange) mRange = norm.match(/\b(20\d{2})\s*(?:\.\.|–|—|-)\s*(20\d{2})\b/);
        if (mRange) {
            var a = parseInt(mRange[1], 10);
            var b = parseInt(mRange[2], 10);
            return { min: Math.min(a, b), max: Math.max(a, b) };
        }
        var mN = norm.match(/\b(?:ultimos|last|past)\s+(\d{1,2})\s+(?:anos|years?)\b/);
        if (mN) {
            var n = parseInt(mN[1], 10);
            if (n >= 0 && n <= 20) return { min: curY - n, max: curY };
        }
        if (/\b(?:ultimo ano|last year|past year|last 1 year)\b/.test(norm)) {
            return { min: curY - 1, max: curY };
        }
        return null;
    }

    function matchesYearBounds(item, bounds) {
        if (!bounds) return true;
        var yr = parseInt(String((item && item.year) || ""), 10);
        var pushYr = parseInt(String((item && item.pushed_at) || "").slice(0, 4), 10);
        var eff = Math.max(Number.isFinite(yr) ? yr : 0, Number.isFinite(pushYr) ? pushYr : 0);
        if (!eff) return false;
        return eff >= bounds.min && eff <= bounds.max;
    }

    function applyGuardrailFilters(item, filters) {
        if (filters.prodOnly && (item.gh_archived || !isProductionReady(item))) return false;
        if (filters.fossOnly && !isPermissiveLicense(item)) return false;
        if (filters.cncfOnly && !item.cncf_status) return false;
        if (filters.freshOnly && !isFreshResource(item)) return false;
        return true;
    }

    function fetchJson(url) {
        return fetch(url, { credentials: "same-origin" }).then(function (resp) {
            if (!resp.ok) throw new Error("HTTP " + resp.status);
            return resp.json();
        });
    }

    function loadAdvisorIndex() {
        if (state.index) return Promise.resolve(state.index);
        if (!state.indexPromise) {
            state.indexPromise = fetchJson("/api/advisor-index.json").then(function (data) {
                state.index = data;
                return data;
            }).catch(function (err) {
                state.indexPromise = null;
                throw err;
            });
        }
        return state.indexPromise;
    }

    function loadCategoryJson(slug) {
        if (state.catCache.has(slug)) return Promise.resolve(state.catCache.get(slug));
        return fetchJson("/api/categories/" + encodeURIComponent(slug) + ".json").then(function (data) {
            state.catCache.set(slug, data);
            return data;
        }).catch(function () {
            return null;
        });
    }

    function expandQueryWithSynonyms(rawQuery, synonymsMap) {
        var normQuery = stripDiacritics(rawQuery);
        var baseTokens = tokenize(normQuery);
        var expandedTokens = baseTokens.slice();
        var seenTok = {};
        var boostedSlugs = {};
        baseTokens.forEach(function (t) { seenTok[t] = true; });

        var syn = synonymsMap || {};
        Object.keys(syn).forEach(function (phrase) {
            var normPhrase = stripDiacritics(phrase);
            var matched = false;
            if (normPhrase.indexOf(" ") !== -1) {
                matched = normQuery.indexOf(normPhrase) !== -1;
            } else {
                matched = Boolean(seenTok[normPhrase]);
            }
            if (!matched) return;
            var targets = syn[phrase] || [];
            for (var i = 0; i < targets.length; i += 1) {
                var target = String(targets[i] || "").toLowerCase();
                if (!target) continue;
                boostedSlugs[target] = (boostedSlugs[target] || 0) + 1;
                if (!seenTok[target]) {
                    seenTok[target] = true;
                    expandedTokens.push(target);
                }
            }
        });

        return { tokens: expandedTokens, baseTokens: baseTokens, boostedSlugs: boostedSlugs, normQuery: normQuery };
    }

    function extractDynamicFollowups(rawMarkdown) {
        var text = String(rawMarkdown || "").replace(new RegExp("\\r\\n", "g"), "\n");
        var followups = [];
        var lineRe = new RegExp("^FOLLOWUPS:\\s*(.+)$", "im");
        var m = text.match(lineRe);
        if (m && m[1]) {
            var parts = m[1].split("|");
            for (var i = 0; i < parts.length; i += 1) {
                var item = parts[i].trim().replace(new RegExp("^[-*•]\\s+"), "").replace(new RegExp("^[\"'`]+|[\"'`]+$", "g"), "").trim();
                if (item.length >= 10 && item.length <= 140 && followups.indexOf(item) === -1) {
                    followups.push(item);
                    if (followups.length >= 3) break;
                }
            }
            text = text.replace(new RegExp("\\n?^FOLLOWUPS:.*$", "gim"), "").trim();
        }
        // Strip incomplete trailing FOLLOWUPS prefix during live SSE streaming so it never flickers
        text = text.replace(new RegExp("\\nF(?:O(?:L(?:L(?:O(?:W(?:U(?:P(?:S(?::[^\\n]*)?)?)?)?)?)?)?)?)?$", "i"), "").trim();
        return { cleanMarkdown: text, followups: followups };
    }

    function retrieveFromIndex(indexData, rawQuery, filters, pageSlug, priorContext) {
        var expanded = expandQueryWithSynonyms(rawQuery, indexData.multilingual_synonyms);
        var tokens = expanded.tokens;
        var boostedSlugs = expanded.boostedSlugs;
        var activeFilters = filters || state.filters;
        var normQuery = expanded.normQuery;

        var priorTokens = [];
        var priorTokenSet = {};
        var priorCandidates = [];
        if (priorContext && typeof priorContext === "object") {
            if (priorContext.prevQuery) {
                var pExp = expandQueryWithSynonyms(priorContext.prevQuery, indexData.multilingual_synonyms);
                var curTokSet = {};
                tokens.forEach(function (tk) { curTokSet[tk] = true; });
                pExp.tokens.forEach(function (pt) {
                    if (!curTokSet[pt] && !priorTokenSet[pt]) {
                        priorTokenSet[pt] = true;
                        priorTokens.push(pt);
                    }
                });
                Object.keys(pExp.boostedSlugs || {}).forEach(function (bs) {
                    if (!boostedSlugs[bs]) boostedSlugs[bs] = 0.45 * pExp.boostedSlugs[bs];
                });
            }
            if (Array.isArray(priorContext.prevCandidates)) {
                priorCandidates = priorContext.prevCandidates.slice(0, 3);
            }
        }

        var cats = Array.isArray(indexData.categories) ? indexData.categories : [];
        var rankedCats = cats.map(function (cat) {
            var score = 0;
            var slug = String(cat.slug || "").toLowerCase();
            var titleNorm = stripDiacritics((cat.title || "") + " " + (cat.long_title || ""));
            var dimNorm = stripDiacritics(cat.dim || "");
            var kwSet = {};
            (cat.kw || []).forEach(function (k) { kwSet[stripDiacritics(k)] = true; });
            var tagNorm = stripDiacritics((cat.tags || []).join(" "));

            if (activeFilters.boostPage && pageSlug && slug === pageSlug.toLowerCase()) {
                score += 18;
            }
            if (boostedSlugs[slug]) {
                score += 10 * boostedSlugs[slug];
            }
            if (normQuery && titleNorm && normQuery.indexOf(stripDiacritics(cat.title || "")) !== -1 && (cat.title || "").length >= 3) {
                score += 12;
            }

            for (var i = 0; i < tokens.length; i += 1) {
                var t = tokens[i];
                if (slug === t) score += 14;
                else if (slug.indexOf(t) !== -1 && t.length >= 3) score += 7;
                if (titleNorm.indexOf(t) !== -1 && t.length >= 3) score += 6;
                if (kwSet[t]) score += 4.5;
                else if (tagNorm.indexOf(t) !== -1 && t.length >= 3) score += 3.5;
                if (dimNorm.indexOf(t) !== -1 && t.length >= 4) score += 1.5;
            }

            // Multi-turn carry-over weight (0.45x) for prior-turn tokens
            for (var pi = 0; pi < priorTokens.length; pi += 1) {
                var pt = priorTokens[pi];
                if (slug === pt) score += 14 * 0.45;
                else if (slug.indexOf(pt) !== -1 && pt.length >= 3) score += 7 * 0.45;
                if (titleNorm.indexOf(pt) !== -1 && pt.length >= 3) score += 6 * 0.45;
                if (kwSet[pt]) score += 4.5 * 0.45;
            }

            // Preview title bonus
            var previews = Array.isArray(cat.top) ? cat.top : [];
            for (var p = 0; p < previews.length; p += 1) {
                var pTitle = stripDiacritics(previews[p].t || "");
                for (var j = 0; j < expanded.baseTokens.length; j += 1) {
                    var bt = expanded.baseTokens[j];
                    if (bt.length >= 3 && pTitle.indexOf(bt) !== -1) score += 5;
                }
            }

            if (score > 0 && Number(cat.fresh || 0) > 0) score += 0.5;
            return { cat: cat, score: score };
        }).filter(function (x) { return x.score > 0; })
          .sort(function (a, b) { return b.score - a.score; });

        if (rankedCats.length === 0 && pageSlug) {
            var pageCat = cats.find(function (c) { return c.slug === pageSlug; });
            if (pageCat) rankedCats.push({ cat: pageCat, score: 1 });
        }
        if (rankedCats.length === 0) {
            ["kubernetes", "ai-agents-mcp", "terraform", "monitoring"].forEach(function (fallbackSlug) {
                var fc = cats.find(function (c) { return c.slug === fallbackSlug; });
                if (fc) rankedCats.push({ cat: fc, score: 0.5 });
            });
        }

        var topCatSlugs = rankedCats.slice(0, 4).map(function (x) { return x.cat; });
        var topCatSet = {};
        topCatSlugs.forEach(function (c) { topCatSet[c.slug] = true; });

        var bps = Array.isArray(indexData.blueprints) ? indexData.blueprints : [];
        var rankedBps = bps.map(function (bp) {
            var bScore = 0;
            var bpHay = stripDiacritics([bp.t, bp.badge, bp.cat, bp.cat_t, bp.trk_t, bp.sum, (bp.clouds || []).join(" "), (bp.roles || []).join(" ")].join(" "));
            if (topCatSet[bp.cat]) bScore += 5;
            if (activeFilters.boostPage && pageSlug && bp.cat === pageSlug) bScore += 8;
            for (var i = 0; i < tokens.length; i += 1) {
                var tk = tokens[i];
                if (tk.length >= 2 && bpHay.indexOf(tk) !== -1) bScore += (tk.length >= 4 ? 3.5 : 2);
            }
            for (var pi = 0; pi < priorTokens.length; pi += 1) {
                var ptk = priorTokens[pi];
                if (ptk.length >= 2 && bpHay.indexOf(ptk) !== -1) bScore += (ptk.length >= 4 ? 3.5 : 2) * 0.45;
            }
            return { bp: bp, score: bScore };
        }).filter(function (x) { return x.score >= 3.5; })
          .sort(function (a, b) { return b.score - a.score; })
          .slice(0, 3)
          .map(function (x) { return x.bp; });

        // Natural language filter hints without overriding explicit toggles
        var hintFoss = new RegExp("\\b(apache-2\\.0|apache 2|mit license|permissive|foss|open source|open-source)\\b").test(normQuery);
        var hintCncf = new RegExp("\\b(cncf|graduated|incubating)\\b").test(normQuery);
        var nlYearBounds = extractQueryYearBounds(rawQuery);

        var videos = [];
        var seenVid = {};
        topCatSlugs.forEach(function (c) {
            (c.videos || []).forEach(function (v) {
                if (v && v.u && !seenVid[v.u] && videos.length < 3) {
                    seenVid[v.u] = true;
                    videos.push(v);
                }
            });
        });

        var clarifiers = (topCatSlugs[0] && Array.isArray(topCatSlugs[0].clarifiers))
            ? topCatSlugs[0].clarifiers.slice(0, 3)
            : [];

        return Promise.all(topCatSlugs.map(function (c) {
            return loadCategoryJson(c.slug).then(function (data) {
                return { meta: c, data: data };
            });
        })).then(function (loadedCats) {
            var seenUrl = {};
            var candidates = [];

            function pushCandidate(item, catMeta, carryBonus) {
                if (!item || !item.url || !isSafeUrl(item.url)) return;
                var normUrl = String(item.url).trim().replace(new RegExp("/+$"), "").toLowerCase();
                if (seenUrl[normUrl]) return;
                if (!applyGuardrailFilters(item, activeFilters)) return;

                var hayTitle = stripDiacritics(item.title || "");
                var hayAll = stripDiacritics((item.title || "") + " " + (item.summary || "") + " " + (item.tags || []).join(" ") + " " + catMeta.slug);
                var rScore = carryBonus || 0;

                for (var i = 0; i < tokens.length; i += 1) {
                    var tk = tokens[i];
                    if (hayTitle.indexOf(tk) !== -1 && tk.length >= 2) rScore += (tk.length >= 4 ? 7 : 4.5);
                    else if (hayAll.indexOf(tk) !== -1 && tk.length >= 3) rScore += 2.6;
                }
                for (var pi = 0; pi < priorTokens.length; pi += 1) {
                    var ptk = priorTokens[pi];
                    if (hayTitle.indexOf(ptk) !== -1 && ptk.length >= 2) rScore += (ptk.length >= 4 ? 7 : 4.5) * 0.45;
                    else if (hayAll.indexOf(ptk) !== -1 && ptk.length >= 3) rScore += 2.6 * 0.45;
                }
                if (activeFilters.boostPage && pageSlug && catMeta.slug === pageSlug) rScore += 5;
                if (boostedSlugs[catMeta.slug]) rScore += 3;

                var curStars = Number(item.stars || 0);
                rScore += curStars * 2.2;
                var ghStars = Number(item.gh_stars || 0);
                if (ghStars > 0) rScore += Math.min(8, Math.log10(ghStars + 10) * 1.55);

                var cncf = String(item.cncf_status || "").toLowerCase();
                if (cncf === "graduated") rScore += hintCncf ? 6.5 : 3.5;
                else if (cncf === "incubating") rScore += hintCncf ? 5.0 : 2.5;
                else if (cncf === "sandbox") rScore += hintCncf ? 3.5 : 1.5;

                var tagsStr = (item.tags || []).join(" ").toUpperCase();
                if (tagsStr.indexOf("DE FACTO STANDARD") !== -1) rScore += 2.5;
                else if (tagsStr.indexOf("ENTERPRISE-STABLE") !== -1) rScore += 1.8;

                if (hintFoss && isPermissiveLicense(item)) rScore += 2.5;
                if (isFreshResource(item)) rScore += 1.5;
                if (nlYearBounds && matchesYearBounds(item, nlYearBounds)) rScore += 5.0;

                seenUrl[normUrl] = true;
                candidates.push({
                    title: String(item.title || "Resource"),
                    url: String(item.url).trim(),
                    category_slug: catMeta.slug,
                    category_title: catMeta.title,
                    category_url: catMeta.url,
                    v1_url: catMeta.v1,
                    year: item.year || null,
                    stars: curStars,
                    gh_stars: ghStars > 0 ? ghStars : null,
                    gh_license: item.gh_license || null,
                    cncf_status: cncf || null,
                    tags: Array.isArray(item.tags) ? item.tags.slice(0, 4) : [],
                    summary: String(item.summary || "").trim(),
                    _score: rScore
                });
            }

            // Carry forward up to 3 top candidates from prior turn so follow-ups keep them in scope
            priorCandidates.forEach(function (pc, idx) {
                if (!pc || !pc.url) return;
                pushCandidate(pc, {
                    slug: pc.category_slug || "",
                    title: pc.category_title || "",
                    url: pc.category_url || "/",
                    v1: pc.v1_url || "/v1/"
                }, Math.max(4, 9 - idx * 1.5));
            });

            loadedCats.forEach(function (lc) {
                var catMeta = lc.meta;
                var catData = lc.data;
                var list = (catData && Array.isArray(catData.resources))
                    ? catData.resources
                    : (catMeta.top || []).map(function (p) {
                        return {
                            title: p.t,
                            url: p.u,
                            year: p.y,
                            stars: p.s,
                            gh_stars: p.gh,
                            gh_license: p.lic,
                            cncf_status: p.cncf,
                            tags: p.tags || [],
                            summary: p.sum
                        };
                    });

                list.forEach(function (item) {
                    pushCandidate(item, catMeta, 0);
                });
            });

            if (nlYearBounds) {
                var bounded = candidates.filter(function (c) { return matchesYearBounds(c, nlYearBounds); });
                if (bounded.length > 0) candidates = bounded;
            }
            candidates.sort(function (a, b) { return b._score - a._score; });
            var topCandidates = candidates.slice(0, 12).map(function (c) {
                var copy = Object.assign({}, c);
                delete copy._score;
                return copy;
            });

            return {
                lang: detectQueryLanguage(rawQuery),
                categories: topCatSlugs.map(function (c) {
                    return { slug: c.slug, title: c.title, url: c.url, v1: c.v1, n: c.n };
                }),
                candidates: topCandidates,
                blueprints: rankedBps,
                videos: videos,
                clarifiers: clarifiers
            };
        });
    }

    function buildLocalSynthesisMarkdown(query, ctx, noticeText) {
        var L = LANG_LABELS[ctx.lang] || LANG_LABELS.en;
        var lines = [];
        if (noticeText) {
            lines.push("> " + noticeText);
            lines.push("");
        }
        if (!ctx.candidates || ctx.candidates.length === 0) {
            lines.push(L.noMatch);
            return lines.join("\n");
        }

        var top = ctx.candidates[0];
        var metaBits = [];
        if (top.cncf_status) metaBits.push("CNCF " + top.cncf_status);
        if (top.gh_license) metaBits.push(top.gh_license);
        if (top.gh_stars) metaBits.push("GitHub " + formatGhStars(top.gh_stars));
        if (top.year) metaBits.push(String(top.year));
        var metaStr = metaBits.length ? " (" + metaBits.join(" · ") + ")" : "";

        lines.push("**" + L.primary + ":** [" + top.title + "](" + top.url + ")" + metaStr);
        if (top.summary) {
            var shortSum = top.summary.length > 260 ? top.summary.slice(0, 257).trim() + "..." : top.summary;
            lines.push(L.why + ": " + shortSum);
        }

        var alts = ctx.candidates.slice(1, 4);
        if (alts.length > 0) {
            lines.push("");
            lines.push("**" + L.alts + ":**");
            alts.forEach(function (item) {
                var badges = [];
                if (item.tags && item.tags[0]) badges.push(item.tags[0]);
                if (item.cncf_status) badges.push("CNCF " + item.cncf_status);
                if (item.gh_license) badges.push(item.gh_license);
                var bStr = badges.length ? " `" + badges.join(" | ") + "`" : "";
                var sum = item.summary ? item.summary.slice(0, 145).trim() + (item.summary.length > 145 ? "..." : "") : "";
                lines.push("- [" + item.title + "](" + item.url + ")" + bStr + (sum ? " — " + sum : ""));
            });
        }

        if (ctx.blueprints && ctx.blueprints.length > 0) {
            lines.push("");
            lines.push("**" + L.bp + ":** [" + ctx.blueprints[0].t + "](" + ctx.blueprints[0].url + ")");
        }

        if (ctx.categories && ctx.categories.length > 0) {
            var catLinks = ctx.categories.slice(0, 2).map(function (c) {
                return "[" + c.title + "](" + c.url + ")";
            }).join(" · ");
            lines.push("");
            lines.push(L.exploreMore + " " + catLinks);
        }

        return lines.join("\n");
    }

    function appendInlineMarkdown(parent, text) {
        var str = String(text || "");
        var tokenRe = new RegExp("(\\[[^\\]]+\\]\\([^\\s)]+\\)|\\*\\*[^*]+\\*\\*|`[^`]+`)", "g");
        var lastIdx = 0;
        var m;
        while ((m = tokenRe.exec(str)) !== null) {
            if (m.index > lastIdx) {
                parent.appendChild(document.createTextNode(str.slice(lastIdx, m.index)));
            }
            var tok = m[0];
            if (tok.startsWith("[")) {
                var splitIdx = tok.indexOf("](");
                var label = tok.slice(1, splitIdx);
                var href = tok.slice(splitIdx + 2, -1);
                if (isSafeUrl(href)) {
                    var a = document.createElement("a");
                    a.href = href;
                    a.textContent = label;
                    if (href.startsWith("https://")) {
                        a.target = "_blank";
                        a.rel = "noopener noreferrer";
                    }
                    parent.appendChild(a);
                } else {
                    parent.appendChild(document.createTextNode(label));
                }
            } else if (tok.startsWith("**")) {
                var strong = document.createElement("strong");
                strong.textContent = tok.slice(2, -2);
                parent.appendChild(strong);
            } else if (tok.startsWith("`")) {
                var code = document.createElement("code");
                code.textContent = tok.slice(1, -1);
                parent.appendChild(code);
            }
            lastIdx = tokenRe.lastIndex;
        }
        if (lastIdx < str.length) {
            parent.appendChild(document.createTextNode(str.slice(lastIdx)));
        }
    }

    function parseMarkdownTableCells(rowLine) {
        var trimmed = String(rowLine || "").trim();
        if (trimmed.startsWith("|")) trimmed = trimmed.slice(1);
        if (trimmed.endsWith("|")) trimmed = trimmed.slice(0, -1);
        return trimmed.split("|").map(function (c) { return c.trim(); });
    }

    function renderSafeMarkdownInto(container, markdownText, langCode) {
        while (container.firstChild) container.removeChild(container.firstChild);
        var L = LANG_LABELS[langCode || "en"] || LANG_LABELS.en;
        var lines = String(markdownText || "").replace(new RegExp("\\r\\n", "g"), "\n").split("\n");
        var currentList = null;
        var currentListTag = "";
        var orderedRe = new RegExp("^\\d+\\.\\s+");
        var fenceRe = new RegExp("^```([A-Za-z0-9_+.-]*)\\s*$");
        var tableSepRe = new RegExp("^\\|?\\s*:?-{2,}:?(?:\\s*\\|\\s*:?-{2,}:?)+\\s*\\|?$");

        for (var i = 0; i < lines.length; i += 1) {
            var rawLine = lines[i];
            var line = rawLine.trim();

            // Fenced code blocks (handles unclosed fences smoothly during live SSE streaming)
            var fenceMatch = fenceRe.exec(line);
            if (fenceMatch) {
                currentList = null;
                currentListTag = "";
                var codeLang = fenceMatch[1] || "code";
                var codeLines = [];
                var j = i + 1;
                while (j < lines.length && !lines[j].trim().startsWith("```")) {
                    codeLines.push(lines[j]);
                    j += 1;
                }
                i = j;
                var codeWrap = document.createElement("div");
                codeWrap.className = "nb-advisor-codeblock";
                var bar = document.createElement("div");
                bar.className = "nb-advisor-codeblock__bar";
                var langSpan = document.createElement("span");
                langSpan.textContent = codeLang;
                var copyWrap = document.createElement("span");
                copyWrap.className = "nb-advisor-copy-wrap";
                var cBtn = document.createElement("button");
                cBtn.type = "button";
                cBtn.className = "nb-advisor-copy-btn";
                cBtn.textContent = L.copyCode || "Copy";
                var cTip = document.createElement("span");
                cTip.className = "nb-advisor-copy-tip";
                if (typeof cTip.setAttribute === "function") cTip.setAttribute("role", "status");
                var codeText = codeLines.join("\n");
                if (typeof cBtn.addEventListener === "function") {
                    (function (btnEl, tipEl, txt) {
                        btnEl.addEventListener("click", function () {
                            copyWithStatus(btnEl, tipEl, txt, L.copied, L.copyFailed);
                        });
                    })(cBtn, cTip, codeText);
                }
                copyWrap.appendChild(cBtn);
                copyWrap.appendChild(cTip);
                bar.appendChild(langSpan);
                bar.appendChild(copyWrap);
                codeWrap.appendChild(bar);
                var pre = document.createElement("pre");
                if (typeof pre.setAttribute === "function") pre.setAttribute("tabindex", "0");
                var codeEl = document.createElement("code");
                codeEl.textContent = codeText;
                pre.appendChild(codeEl);
                codeWrap.appendChild(pre);
                container.appendChild(codeWrap);
                continue;
            }

            if (!line) {
                currentList = null;
                currentListTag = "";
                continue;
            }

            // GFM comparison tables
            if (line.indexOf("|") !== -1 && (i + 1) < lines.length && tableSepRe.test(lines[i + 1].trim())) {
                currentList = null;
                currentListTag = "";
                var headerCells = parseMarkdownTableCells(line);
                var tWrap = document.createElement("div");
                tWrap.className = "nb-advisor-table-wrap";
                if (typeof tWrap.setAttribute === "function") {
                    tWrap.setAttribute("tabindex", "0");
                    tWrap.setAttribute("role", "region");
                    tWrap.setAttribute("aria-label", "Architecture comparison table");
                }
                var tbl = document.createElement("table");
                tbl.className = "nb-advisor-table";
                var thead = document.createElement("thead");
                var htr = document.createElement("tr");
                for (var hc = 0; hc < headerCells.length; hc += 1) {
                    var th = document.createElement("th");
                    if (typeof th.setAttribute === "function") th.setAttribute("scope", "col");
                    appendInlineMarkdown(th, headerCells[hc]);
                    htr.appendChild(th);
                }
                thead.appendChild(htr);
                tbl.appendChild(thead);

                var tbody = document.createElement("tbody");
                var r = i + 2;
                while (r < lines.length && lines[r].trim() && lines[r].trim().indexOf("|") !== -1) {
                    var rowCells = parseMarkdownTableCells(lines[r]);
                    var tr = document.createElement("tr");
                    for (var tc = 0; tc < headerCells.length; tc += 1) {
                        var td = document.createElement("td");
                        appendInlineMarkdown(td, rowCells[tc] || "");
                        tr.appendChild(td);
                    }
                    tbody.appendChild(tr);
                    r += 1;
                }
                i = r - 1;
                tbl.appendChild(tbody);
                tWrap.appendChild(tbl);
                container.appendChild(tWrap);
                continue;
            }

            if (line.startsWith("> ")) {
                currentList = null;
                currentListTag = "";
                var bq = document.createElement("div");
                bq.className = "nb-advisor-notice";
                appendInlineMarkdown(bq, line.slice(2));
                container.appendChild(bq);
                continue;
            }
            if (line.startsWith("- ") || line.startsWith("* ")) {
                if (!currentList || currentListTag !== "ul") {
                    currentList = document.createElement("ul");
                    currentList.className = "nb-advisor-md-list";
                    currentListTag = "ul";
                    container.appendChild(currentList);
                }
                var li = document.createElement("li");
                appendInlineMarkdown(li, line.slice(2));
                currentList.appendChild(li);
                continue;
            }
            if (orderedRe.test(line)) {
                if (!currentList || currentListTag !== "ol") {
                    currentList = document.createElement("ol");
                    currentList.className = "nb-advisor-md-list nb-advisor-md-list--ol";
                    currentListTag = "ol";
                    container.appendChild(currentList);
                }
                var oli = document.createElement("li");
                appendInlineMarkdown(oli, line.replace(orderedRe, ""));
                currentList.appendChild(oli);
                continue;
            }
            currentList = null;
            currentListTag = "";
            if (line.startsWith("### ") || line.startsWith("## ")) {
                var h = document.createElement("p");
                h.className = "nb-advisor-md-heading";
                appendInlineMarkdown(h, line.replace(new RegExp("^#{2,4}\\s+"), ""));
                container.appendChild(h);
                continue;
            }
            var p = document.createElement("p");
            p.className = "nb-advisor-md-p";
            appendInlineMarkdown(p, line);
            container.appendChild(p);
        }
    }

    function buildGroundedPromptText(query, ctx) {
        var lines = [
            "You are a Principal Cloud Native & Kubernetes Architect.",
            "Answer the user question using ONLY these verified Nubenetes V2 references (reply in the same language as the user question, English by default):",
            "",
            "Question: " + query,
            ""
        ];
        if (ctx.blueprints && ctx.blueprints.length > 0) {
            lines.push("Architecture Blueprints:");
            ctx.blueprints.slice(0, 2).forEach(function (bp) {
                lines.push("- " + bp.t + " (https://nubenetes.com" + bp.url + ") — " + bp.badge);
            });
            lines.push("");
        }
        lines.push("Verified References:");
        (ctx.candidates || []).slice(0, 8).forEach(function (r, idx) {
            var meta = [r.tags && r.tags[0], r.cncf_status ? "CNCF " + r.cncf_status : "", r.gh_license || "", r.gh_stars ? formatGhStars(r.gh_stars) + " stars" : ""].filter(Boolean).join(" | ");
            lines.push((idx + 1) + ". " + r.title + " (" + r.url + ")" + (meta ? " [" + meta + "]" : "") + (r.summary ? " — " + r.summary.slice(0, 180) : ""));
        });
        lines.push("");
        lines.push("Compare the top trade-offs, call out licensing/maturity implications, and recommend a concrete stack.");
        return lines.join("\n");
    }

    function setStatusPill(mode) {
        var pill = state.els.statusPill;
        if (!pill) return;
        if (mode === "edge") {
            pill.textContent = "✨ Grounded Edge AI";
            pill.className = "nb-advisor-status-pill is-edge";
        } else if (mode === "byok") {
            pill.textContent = "🔑 BYOK Gemini";
            pill.className = "nb-advisor-status-pill is-byok";
        } else if (mode === "ondevice") {
            pill.textContent = "🧠 On-Device AI";
            pill.className = "nb-advisor-status-pill is-ondevice";
        } else if (mode === "capped") {
            pill.textContent = "⚡ Instant Local Synthesis";
            pill.className = "nb-advisor-status-pill is-capped";
        } else {
            pill.textContent = "⚡ Instant Advisor";
            pill.className = "nb-advisor-status-pill";
        }
    }

    function streamFromWorker(endpoint, query, ctx, onDelta, signal) {
        var payload = {
            query: query,
            lang: ctx.lang,
            page_slug: state.pageSlug || "",
            filters: state.filters,
            candidates: (ctx.candidates || []).slice(0, 12),
            blueprints: (ctx.blueprints || []).slice(0, 3),
            videos: (ctx.videos || []).slice(0, 3),
            history: state.history.slice(-4)
        };
        return fetch(endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
            signal: signal
        }).then(function (resp) {
            if (!resp.ok) {
                return resp.json().catch(function () { return {}; }).then(function (errBody) {
                    var e = new Error(errBody.reason || ("HTTP " + resp.status));
                    e.status = resp.status;
                    e.reason = errBody.reason || "";
                    throw e;
                });
            }
            if (!resp.body || typeof resp.body.getReader !== "function") {
                return resp.text().then(function (txt) {
                    onDelta(txt);
                    return { ok: true, fullText: txt };
                });
            }
            var reader = resp.body.getReader();
            var decoder = new TextDecoder();
            var buf = "";
            var fullText = "";

            function pump() {
                return reader.read().then(function (res) {
                    if (res.done) return { ok: true, fullText: fullText };
                    buf += decoder.decode(res.value, { stream: true });
                    var parts = buf.split("\n\n");
                    buf = parts.pop() || "";
                    for (var i = 0; i < parts.length; i += 1) {
                        var lines = parts[i].split("\n");
                        for (var j = 0; j < lines.length; j += 1) {
                            var line = lines[j].trim();
                            if (!line.startsWith("data:")) continue;
                            var jsonStr = line.slice(5).trim();
                            if (!jsonStr || jsonStr === "[DONE]") continue;
                            try {
                                var evt = JSON.parse(jsonStr);
                                if (evt.text) {
                                    fullText += evt.text;
                                    onDelta(fullText);
                                }
                            } catch (_) {}
                        }
                    }
                    return pump();
                });
            }
            return pump();
        });
    }

    function streamFromByokGemini(apiKey, query, ctx, onDelta, signal) {
        var sysText = (
            "You are the Nubenetes V2 AI Architect Advisor. Reply in English by default, " +
            "or in the exact language of the user's question (e.g. Spanish, French, German, Portuguese). " +
            "Use ONLY the provided verified Nubenetes V2 references, licenses, CNCF statuses, and blueprints. " +
            "Never invent URLs. Structure concisely with: Primary Recommendation, Trade-offs vs Alternatives, " +
            "and matching Blueprint/Video."
        );
        var userText = buildGroundedPromptText(query, ctx);
        var url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:streamGenerateContent?alt=sse";
        return fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "x-goog-api-key": apiKey
            },
            body: JSON.stringify({
                systemInstruction: { parts: [{ text: sysText }] },
                contents: [{ role: "user", parts: [{ text: userText }] }],
                generationConfig: {
                    temperature: 0.2,
                    maxOutputTokens: 850,
                    thinkingConfig: { thinkingBudget: 0 }
                }
            }),
            signal: signal
        }).then(function (resp) {
            if (!resp.ok) throw new Error("BYOK HTTP " + resp.status);
            var reader = resp.body.getReader();
            var decoder = new TextDecoder();
            var buf = "";
            var fullText = "";

            function pump() {
                return reader.read().then(function (res) {
                    if (res.done) return { ok: true, fullText: fullText };
                    buf += decoder.decode(res.value, { stream: true });
                    var lines = buf.split("\n");
                    buf = lines.pop() || "";
                    for (var i = 0; i < lines.length; i += 1) {
                        var line = lines[i].trim();
                        if (!line.startsWith("data:")) continue;
                        try {
                            var obj = JSON.parse(line.slice(5).trim());
                            var parts = obj.candidates && obj.candidates[0] && obj.candidates[0].content && obj.candidates[0].content.parts;
                            if (parts && parts[0] && parts[0].text) {
                                fullText += parts[0].text;
                                onDelta(fullText);
                            }
                        } catch (_) {}
                    }
                    return pump();
                });
            }
            return pump();
        });
    }

    function tryOnDeviceLanguageModel(query, ctx) {
        if (typeof window === "undefined" || typeof window.LanguageModel === "undefined") {
            return Promise.resolve(null);
        }
        return window.LanguageModel.availability().then(function (avail) {
            if (avail !== "available") return null;
            return window.LanguageModel.create({
                systemPrompt: "You are the Nubenetes V2 AI Architect Advisor. Respond concisely in the user's language using only the provided references."
            }).then(function (session) {
                return session.prompt(buildGroundedPromptText(query, ctx)).then(function (out) {
                    if (session && typeof session.destroy === "function") session.destroy();
                    return out || null;
                });
            });
        }).catch(function () {
            return null;
        });
    }

    function appendResultCards(cardHost, query, ctx) {
        var L = LANG_LABELS[ctx.lang] || LANG_LABELS.en;

        // 1. Architecture Blueprints
        if (ctx.blueprints && ctx.blueprints.length > 0) {
            var bpWrap = document.createElement("div");
            bpWrap.className = "nb-advisor-section";
            var bpH = document.createElement("div");
            bpH.className = "nb-advisor-section-title";
            bpH.textContent = "📐 " + L.bp;
            bpWrap.appendChild(bpH);
            ctx.blueprints.slice(0, 2).forEach(function (bp) {
                if (!isSafeUrl(bp.url)) return;
                var a = document.createElement("a");
                a.className = "nb-advisor-bp-card";
                a.href = bp.url;
                if (bp.svg && isSafeUrl(bp.svg)) {
                    var img = document.createElement("img");
                    img.src = bp.svg;
                    img.alt = bp.t;
                    img.loading = "lazy";
                    img.decoding = "async";
                    img.className = "nb-advisor-bp-thumb";
                    a.appendChild(img);
                }
                var body = document.createElement("div");
                body.className = "nb-advisor-bp-body";
                var t = document.createElement("div");
                t.className = "nb-advisor-bp-title";
                t.textContent = bp.t;
                body.appendChild(t);
                if (bp.badge) {
                    var b = document.createElement("div");
                    b.className = "nb-advisor-bp-badge";
                    b.textContent = bp.badge;
                    body.appendChild(b);
                }
                a.appendChild(body);
                bpWrap.appendChild(a);
            });
            cardHost.appendChild(bpWrap);
        }

        // 2. Verified Reference Cards
        if (ctx.candidates && ctx.candidates.length > 0) {
            var refWrap = document.createElement("div");
            refWrap.className = "nb-advisor-section";
            var refH = document.createElement("div");
            refH.className = "nb-advisor-section-title";
            refH.textContent = "🏆 " + L.refs;
            refWrap.appendChild(refH);

            ctx.candidates.slice(0, 5).forEach(function (item) {
                var card = document.createElement("div");
                card.className = "nb-advisor-ref-card";

                var topRow = document.createElement("div");
                topRow.className = "nb-advisor-ref-top";

                var link = document.createElement("a");
                link.className = "nb-advisor-ref-link";
                link.textContent = item.title + (isExternalSafeUrl(item.url) ? " ↗" : "");
                link.href = isSafeUrl(item.url) ? item.url : item.category_url;
                if (isExternalSafeUrl(item.url)) {
                    link.target = "_blank";
                    link.rel = "noopener noreferrer";
                }
                topRow.appendChild(link);

                var catPill = document.createElement("a");
                catPill.className = "nb-advisor-cat-pill";
                catPill.href = item.category_url;
                catPill.textContent = item.category_title;
                topRow.appendChild(catPill);
                card.appendChild(topRow);

                var metaRow = document.createElement("div");
                metaRow.className = "nb-advisor-meta-row";
                if (item.stars > 0) {
                    var st = document.createElement("span");
                    st.className = "nb-advisor-badge";
                    st.textContent = "🌟 " + item.stars + "/5";
                    metaRow.appendChild(st);
                }
                if (item.gh_stars) {
                    var gh = document.createElement("span");
                    gh.className = "nb-advisor-badge";
                    gh.textContent = "⭐ " + formatGhStars(item.gh_stars);
                    metaRow.appendChild(gh);
                }
                if (item.cncf_status) {
                    var cn = document.createElement("span");
                    cn.className = "nb-advisor-badge is-cncf";
                    cn.textContent = "CNCF " + item.cncf_status;
                    metaRow.appendChild(cn);
                }
                if (item.gh_license) {
                    var lc = document.createElement("span");
                    lc.className = "nb-advisor-badge is-lic";
                    lc.textContent = item.gh_license;
                    metaRow.appendChild(lc);
                }
                if (item.tags && item.tags[0]) {
                    var tg = document.createElement("span");
                    tg.className = "nb-advisor-badge";
                    tg.textContent = item.tags[0];
                    metaRow.appendChild(tg);
                }
                card.appendChild(metaRow);

                if (item.summary) {
                    var desc = document.createElement("p");
                    desc.className = "nb-advisor-ref-desc";
                    desc.textContent = item.summary.length > 190 ? item.summary.slice(0, 187).trim() + "..." : item.summary;
                    card.appendChild(desc);
                }

                refWrap.appendChild(card);
            });
            cardHost.appendChild(refWrap);
        }

        // 3. Videos + V1 escape hatch
        if ((ctx.videos && ctx.videos.length > 0) || (ctx.categories && ctx.categories[0])) {
            var vWrap = document.createElement("div");
            vWrap.className = "nb-advisor-inline-links";
            (ctx.videos || []).slice(0, 2).forEach(function (v) {
                if (!isSafeUrl(v.u)) return;
                var va = document.createElement("a");
                va.className = "nb-advisor-chip-link";
                va.href = v.u;
                va.textContent = "🎥 " + v.t;
                if (isExternalSafeUrl(v.u)) {
                    va.target = "_blank";
                    va.rel = "noopener noreferrer";
                }
                vWrap.appendChild(va);
            });
            if (ctx.categories && ctx.categories[0] && isSafeUrl(ctx.categories[0].v1)) {
                var v1a = document.createElement("a");
                v1a.className = "nb-advisor-chip-link is-muted";
                v1a.href = ctx.categories[0].v1;
                v1a.textContent = "📚 " + L.v1Label;
                vWrap.appendChild(v1a);
            }
            cardHost.appendChild(vWrap);
        }

        // 4. Option C Handoff Bar
        var promptStr = buildGroundedPromptText(query, ctx);
        var handoff = document.createElement("div");
        handoff.className = "nb-advisor-handoff";

        var copyBtn = document.createElement("button");
        copyBtn.type = "button";
        copyBtn.className = "nb-advisor-handoff-btn is-primary";
        copyBtn.textContent = "📋 " + L.copyPrompt;
        copyBtn.addEventListener("click", function () {
            var done = function () {
                copyBtn.textContent = "✅ " + L.copied;
                setTimeout(function () { copyBtn.textContent = "📋 " + L.copyPrompt; }, 1800);
            };
            if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
                navigator.clipboard.writeText(promptStr).then(done).catch(done);
            } else {
                done();
            }
        });
        handoff.appendChild(copyBtn);

        var shareBtn = document.createElement("button");
        shareBtn.type = "button";
        shareBtn.className = "nb-advisor-handoff-btn";
        shareBtn.textContent = "🔗 " + L.shareQ;
        shareBtn.addEventListener("click", function () {
            var pathname = (window.location && window.location.pathname) ? String(window.location.pathname) : "/";
            var shareUrl = "https://nubenetes.com" + pathname + "?ask=" + encodeURIComponent(query);
            var sDone = function () {
                shareBtn.textContent = "✅ " + L.linkCopied;
                setTimeout(function () { shareBtn.textContent = "🔗 " + L.shareQ; }, 1800);
            };
            if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
                navigator.clipboard.writeText(shareUrl).then(sDone).catch(sDone);
            } else {
                sDone();
            }
        });
        handoff.appendChild(shareBtn);

        var shortEnc = encodeURIComponent(promptStr.slice(0, 1800));
        [
            { label: "ChatGPT ↗", url: "https://chatgpt.com/?q=" + shortEnc },
            { label: "Claude ↗", url: "https://claude.ai/new?q=" + shortEnc },
            { label: "Perplexity ↗", url: "https://www.perplexity.ai/search?q=" + shortEnc }
        ].forEach(function (target) {
            var ext = document.createElement("a");
            ext.className = "nb-advisor-handoff-btn";
            ext.href = target.url;
            ext.target = "_blank";
            ext.rel = "noopener noreferrer";
            ext.textContent = target.label;
            handoff.appendChild(ext);
        });
        cardHost.appendChild(handoff);
    }

    function renderFollowupChips(clarifiersHost, ctx) {
        if (!clarifiersHost) return;
        while (clarifiersHost.firstChild) clarifiersHost.removeChild(clarifiersHost.firstChild);
        if (!ctx || !ctx.clarifiers || ctx.clarifiers.length === 0) return;
        var cWrap = document.createElement("div");
        cWrap.className = "nb-advisor-clarifiers";
        ctx.clarifiers.forEach(function (cText) {
            var cb = document.createElement("button");
            cb.type = "button";
            cb.className = "nb-advisor-clarifier-chip";
            cb.textContent = "↳ " + cText;
            cb.addEventListener("click", function () {
                submitQuery(cText);
            });
            cWrap.appendChild(cb);
        });
        clarifiersHost.appendChild(cWrap);
    }

    function buildAssistantTurnDom(L) {
        var bubble = appendMessageBubble("assistant", "");
        var leftCol = document.createElement("div");
        leftCol.className = "nb-advisor-left-col";
        var narrativeWrap = document.createElement("div");
        narrativeWrap.className = "nb-advisor-narrative-wrap";
        var narrativeBar = document.createElement("div");
        narrativeBar.className = "nb-advisor-narrative-bar";
        narrativeBar.hidden = true;
        var copyWrap = document.createElement("span");
        copyWrap.className = "nb-advisor-copy-wrap";
        var copyAnsBtn = document.createElement("button");
        copyAnsBtn.type = "button";
        copyAnsBtn.className = "nb-advisor-copy-btn";
        copyAnsBtn.textContent = "📋 " + (L.copyAnswer || "Copy Answer");
        var copyAnsTip = document.createElement("span");
        copyAnsTip.className = "nb-advisor-copy-tip";
        copyAnsTip.setAttribute("role", "status");
        copyWrap.appendChild(copyAnsBtn);
        copyWrap.appendChild(copyAnsTip);
        narrativeBar.appendChild(copyWrap);
        var narrativeEl = document.createElement("div");
        narrativeEl.className = "nb-advisor-narrative";
        narrativeWrap.appendChild(narrativeEl);
        narrativeWrap.appendChild(narrativeBar);
        var clarifiersHost = document.createElement("div");
        clarifiersHost.className = "nb-advisor-clarifiers-host";
        leftCol.appendChild(narrativeWrap);
        leftCol.appendChild(clarifiersHost);
        var cardsHost = document.createElement("div");
        cardsHost.className = "nb-advisor-cards";
        bubble.appendChild(leftCol);
        bubble.appendChild(cardsHost);
        return {
            bubble: bubble,
            narrativeEl: narrativeEl,
            narrativeBar: narrativeBar,
            copyAnsBtn: copyAnsBtn,
            copyAnsTip: copyAnsTip,
            clarifiersHost: clarifiersHost,
            cardsHost: cardsHost
        };
    }

    function bindCopyAnswer(turnDom, mdText, L) {
        if (!turnDom || !turnDom.copyAnsBtn || !turnDom.narrativeBar) return;
        turnDom.copyAnsBtn.textContent = "📋 " + (L.copyAnswer || "Copy Answer");
        turnDom.copyAnsBtn.onclick = function () {
            copyWithStatus(turnDom.copyAnsBtn, turnDom.copyAnsTip, mdText, L.copied, L.copyFailed);
        };
        turnDom.narrativeBar.hidden = false;
    }

    function restoreSessionIfPresent() {
        var raw = safeSessionGet(SESSION_KEY);
        if (!raw || !state.els.messages) return false;
        var parsed;
        try {
            parsed = JSON.parse(raw);
        } catch (_) {
            return false;
        }
        if (!parsed || !Array.isArray(parsed.turns) || parsed.turns.length === 0) return false;
        while (state.els.messages.firstChild) state.els.messages.removeChild(state.els.messages.firstChild);
        state.turns = parsed.turns.slice(-8);
        state.history = Array.isArray(parsed.history) ? parsed.history.slice(-16) : [];
        state.lastQuery = String(parsed.lastQuery || "");
        state.lastContext = parsed.lastContext || null;
        if (parsed.filters && typeof parsed.filters === "object") {
            Object.keys(state.filters).forEach(function (k) {
                if (Object.prototype.hasOwnProperty.call(parsed.filters, k)) {
                    state.filters[k] = Boolean(parsed.filters[k]);
                }
            });
            updateFilterButtons();
        }
        var lastMode = resolveActiveMode();
        state.turns.forEach(function (t) {
            if (!t || !t.query) return;
            var ctx = t.ctx || { lang: "en" };
            var L = LANG_LABELS[ctx.lang] || LANG_LABELS.en;
            appendMessageBubble("user", t.query);
            var dom = buildAssistantTurnDom(L);
            renderSafeMarkdownInto(dom.narrativeEl, t.cleanMd || "", ctx.lang);
            bindCopyAnswer(dom, t.cleanMd || "", L);
            renderFollowupChips(dom.clarifiersHost, ctx);
            appendResultCards(dom.cardsHost, t.query, ctx);
            if (t.modeUsed) lastMode = t.modeUsed;
        });
        setStatusPill(lastMode);
        if (state.els.newBtn) state.els.newBtn.hidden = false;
        scrollMessagesIfAllowed(true);
        return true;
    }

    function appendMessageBubble(role, text) {
        var el = document.createElement("div");
        el.className = "nb-advisor-msg nb-advisor-msg--" + role;
        if (role === "user") {
            el.textContent = text;
        }
        state.els.messages.appendChild(el);
        state.els.messages.scrollTop = state.els.messages.scrollHeight;
        return el;
    }

    function buildContextualStarters(indexData) {
        var pathname = (window.location && window.location.pathname) ? String(window.location.pathname) : "/";
        if (state.pageSlug && indexData && Array.isArray(indexData.categories)) {
            var cat = indexData.categories.find(function (c) { return c.slug === state.pageSlug; });
            if (cat) {
                var list = [];
                var tops = Array.isArray(cat.top) ? cat.top : [];
                if (tops.length >= 2 && tops[0].t && tops[1].t) {
                    list.push("Compare " + tops[0].t + " vs " + tops[1].t + " for production in " + cat.title);
                }
                if (Array.isArray(cat.clarifiers) && cat.clarifiers[0]) {
                    list.push(cat.clarifiers[0]);
                }
                list.push("Recommend a permissive Apache-2.0 / MIT stack for " + cat.title);
                list.push("Best " + cat.title + " starting path for a small SRE/Platform team");
                return {
                    ctxText: "📍 Focused on /" + cat.slug + "/ (" + cat.title + " · " + Number(cat.n || 0) + " curated links)",
                    starters: list.slice(0, 4)
                };
            }
        }
        if (pathname.indexOf("/blueprints/") !== -1) {
            return {
                ctxText: "📐 Architecture Blueprints Gallery mode",
                starters: [
                    "Which blueprint best fits multi-cluster Kubernetes security and GitOps?",
                    "Compare blueprints for VMware exit, KubeVirt, and EU sovereign cloud",
                    "Recommend an AI agent, MCP, and RAG architecture blueprint",
                    "¿Qué blueprint recomiendas para observabilidad con OpenTelemetry y eBPF?"
                ]
            };
        }
        if (pathname.indexOf("/videos/") !== -1) {
            return {
                ctxText: "🎥 Agentic Video Hub learning mode",
                starters: [
                    "Best video learning path to go from Docker to production Kubernetes",
                    "Recommend playlists for AI Agents, MCP security, and RAG stacks",
                    "Which official cloud course should I start with for AKS, EKS, or GKE?",
                    "¿Qué playlists recomiendas para aprender GitOps, Terraform y SRE?"
                ]
            };
        }
        return { ctxText: "", starters: STARTER_PROMPTS };
    }

    function populateWelcomeDom(indexData) {
        if (!state.els.messages || state.history.length > 0) return;
        while (state.els.messages.firstChild) state.els.messages.removeChild(state.els.messages.firstChild);
        var welcome = document.createElement("div");
        welcome.className = "nb-advisor-welcome";

        var intro = document.createElement("p");
        intro.textContent = "Describe your goal, team size, compliance needs, or tools in English or any language. Get ranked Nubenetes V2 recommendations with verified licenses, CNCF maturity, SVG blueprints & follow-up Q&A.";
        welcome.appendChild(intro);

        var caps = document.createElement("div");
        caps.className = "nb-advisor-caps";
        [
            "🎯 Stack & Trade-off Reasoning",
            "⚖️ Verified FOSS & CNCF Badges",
            "🌍 English Default · Any Language"
        ].forEach(function (label) {
            var pill = document.createElement("span");
            pill.className = "nb-advisor-cap-pill";
            pill.textContent = label;
            caps.appendChild(pill);
        });
        welcome.appendChild(caps);

        var pack = buildContextualStarters(indexData);
        if (pack.ctxText) {
            var ctxBanner = document.createElement("div");
            ctxBanner.className = "nb-advisor-ctx-banner";
            ctxBanner.textContent = pack.ctxText;
            welcome.appendChild(ctxBanner);
        }

        var starters = document.createElement("div");
        starters.className = "nb-advisor-starters";
        pack.starters.forEach(function (q) {
            var btn = document.createElement("button");
            btn.type = "button";
            btn.className = "nb-advisor-starter-btn";
            btn.textContent = q;
            btn.addEventListener("click", function () { submitQuery(q); });
            starters.appendChild(btn);
        });
        welcome.appendChild(starters);
        state.els.messages.appendChild(welcome);
    }

    function renderWelcomeIfEmpty() {
        if (!state.els.messages || state.history.length > 0) return;
        populateWelcomeDom(state.index);
        if (state.pageSlug && !state.index) {
            loadAdvisorIndex().then(function (data) {
                if (state.history.length === 0) populateWelcomeDom(data);
            }).catch(function () {});
        }
    }

    function resetConversation() {
        if (state.abortCtrl && typeof state.abortCtrl.abort === "function") {
            state.abortCtrl.abort();
        }
        state.history = [];
        state.turns = [];
        state.lastQuery = "";
        state.lastContext = null;
        state.busy = false;
        state.autoScroll = true;
        safeSessionSet(SESSION_KEY, "");
        if (state.els.scrollBtn) state.els.scrollBtn.hidden = true;
        if (state.els.sendBtn) state.els.sendBtn.disabled = false;
        if (state.els.stopBtn) state.els.stopBtn.hidden = true;
        if (state.els.newBtn) state.els.newBtn.hidden = true;
        renderWelcomeIfEmpty();
    }

    function autoSizeComposer(ta) {
        if (!ta || !ta.style) return;
        ta.style.height = "auto";
        var nextH = Math.min(112, Math.max(40, ta.scrollHeight || 40));
        ta.style.height = nextH + "px";
    }

    function submitQuery(rawQuery) {
        var query = String(rawQuery || "").trim();
        if (!query || state.busy) return;
        ensureDialogBuilt();
        if (state.history.length === 0 && state.els.messages) {
            while (state.els.messages.firstChild) state.els.messages.removeChild(state.els.messages.firstChild);
        }

        state.busy = true;
        state.lastQuery = query;
        if (state.els.input) {
            state.els.input.value = "";
            autoSizeComposer(state.els.input);
        }
        if (state.els.sendBtn) state.els.sendBtn.disabled = true;
        if (state.els.stopBtn) state.els.stopBtn.hidden = false;

        state.autoScroll = true;
        if (state.els.scrollBtn) state.els.scrollBtn.hidden = true;
        appendMessageBubble("user", query);
        var turnDom = buildAssistantTurnDom(LANG_LABELS.en);
        var narrativeEl = turnDom.narrativeEl;
        var cardsHost = turnDom.cardsHost;
        narrativeEl.textContent = "🔍 Scanning 171 V2 hubs & 133 blueprints…";

        if (state.abortCtrl && typeof state.abortCtrl.abort === "function") {
            state.abortCtrl.abort();
        }
        state.abortCtrl = (typeof AbortController !== "undefined") ? new AbortController() : null;
        var signal = state.abortCtrl ? state.abortCtrl.signal : undefined;
        var priorContext = state.lastContext;

        loadAdvisorIndex().then(function (indexData) {
            return retrieveFromIndex(indexData, query, state.filters, state.pageSlug, priorContext);
        }).then(function (ctx) {
            var L = LANG_LABELS[ctx.lang] || LANG_LABELS.en;
            narrativeEl.textContent = "✨ Synthesizing architecture recommendation from " + (ctx.candidates ? ctx.candidates.length : 0) + " verified references…";
            var endpoint = getConfiguredEndpoint();
            var byokKey = getByokKey();

            var finishTurn = function (rawFinalMd, modeUsed) {
                var parsed = extractDynamicFollowups(rawFinalMd);
                var cleanMd = parsed.cleanMarkdown || rawFinalMd;
                if (parsed.followups && parsed.followups.length > 0) {
                    ctx.clarifiers = parsed.followups;
                }
                setStatusPill(modeUsed);
                renderSafeMarkdownInto(narrativeEl, cleanMd, ctx.lang);
                bindCopyAnswer(turnDom, cleanMd, L);
                renderFollowupChips(turnDom.clarifiersHost, ctx);
                appendResultCards(cardsHost, query, ctx);
                state.history.push({ role: "user", text: query });
                state.history.push({ role: "assistant", text: cleanMd.slice(0, 800) });
                state.turns.push({
                    query: query,
                    cleanMd: cleanMd,
                    modeUsed: modeUsed,
                    ctx: compactContextForSession(ctx)
                });
                if (state.turns.length > 8) state.turns = state.turns.slice(-8);
                state.lastContext = { prevQuery: query, prevCandidates: (ctx.candidates || []).slice(0, 4) };
                persistSession();
                state.busy = false;
                if (state.els.sendBtn) state.els.sendBtn.disabled = false;
                if (state.els.stopBtn) state.els.stopBtn.hidden = true;
                if (state.els.newBtn) state.els.newBtn.hidden = false;
                scrollMessagesIfAllowed(false);
            };

            if (byokKey) {
                return streamFromByokGemini(byokKey, query, ctx, function (delta) {
                    var liveParsed = extractDynamicFollowups(delta);
                    renderSafeMarkdownInto(narrativeEl, liveParsed.cleanMarkdown, ctx.lang);
                    scrollMessagesIfAllowed(false);
                }, signal).then(function (res) {
                    if (res && res.fullText) finishTurn(res.fullText, "byok");
                    else finishTurn(buildLocalSynthesisMarkdown(query, ctx, ""), "local");
                }).catch(function (err) {
                    if (err && err.name === "AbortError") {
                        state.busy = false;
                        if (state.els.sendBtn) state.els.sendBtn.disabled = false;
                        if (state.els.stopBtn) state.els.stopBtn.hidden = true;
                        narrativeEl.textContent = L.stopped;
                        return;
                    }
                    finishTurn(buildLocalSynthesisMarkdown(query, ctx, L.offlineFallback), "local");
                });
            }

            if (endpoint) {
                return streamFromWorker(endpoint, query, ctx, function (delta) {
                    var liveParsed = extractDynamicFollowups(delta);
                    renderSafeMarkdownInto(narrativeEl, liveParsed.cleanMarkdown, ctx.lang);
                    scrollMessagesIfAllowed(false);
                }, signal).then(function (res) {
                    if (res && res.fullText) finishTurn(res.fullText, "edge");
                    else finishTurn(buildLocalSynthesisMarkdown(query, ctx, ""), "local");
                }).catch(function (err) {
                    if (err && err.name === "AbortError") {
                        state.busy = false;
                        if (state.els.sendBtn) state.els.sendBtn.disabled = false;
                        if (state.els.stopBtn) state.els.stopBtn.hidden = true;
                        narrativeEl.textContent = L.stopped;
                        return;
                    }
                    var isCap = err && (err.status === 429 || String(err.reason || "").indexOf("cap") !== -1);
                    var notice = isCap ? L.capFallback : L.offlineFallback;
                    finishTurn(buildLocalSynthesisMarkdown(query, ctx, notice), isCap ? "capped" : "local");
                });
            }

            return tryOnDeviceLanguageModel(query, ctx).then(function (localAiText) {
                if (localAiText) {
                    finishTurn(localAiText, "ondevice");
                } else {
                    finishTurn(buildLocalSynthesisMarkdown(query, ctx, ""), "local");
                }
            });
        }).catch(function () {
            narrativeEl.textContent = "Could not load /api/advisor-index.json. Please retry or use global search (Cmd/Ctrl+K).";
            state.busy = false;
            if (state.els.sendBtn) state.els.sendBtn.disabled = false;
            if (state.els.stopBtn) state.els.stopBtn.hidden = true;
        });
    }

    function updateFilterButtons() {
        Object.keys(state.els.filterBtns || {}).forEach(function (k) {
            var btn = state.els.filterBtns[k];
            if (!btn) return;
            var pressed = Boolean(state.filters[k]);
            btn.setAttribute("aria-pressed", pressed ? "true" : "false");
            if (k === "boostPage") {
                if (state.pageSlug) {
                    btn.hidden = false;
                    btn.textContent = "📍 /" + state.pageSlug + "/";
                } else {
                    btn.hidden = true;
                }
            }
        });
    }

    function ensureDialogBuilt() {
        if (state.dialog) return state.dialog;

        var dialog = document.createElement("dialog");
        dialog.id = "nb-advisor-dialog";
        dialog.className = "nb-advisor-dialog";
        dialog.setAttribute("closedby", "any");
        dialog.setAttribute("aria-labelledby", "nb-advisor-title");

        var resizeHandle = document.createElement("button");
        resizeHandle.type = "button";
        resizeHandle.id = "nb-advisor-resize-handle";
        resizeHandle.className = "nb-advisor-resize-handle";
        resizeHandle.setAttribute("aria-label", "Resize AI Architect panel. Use Left and Right arrow keys to adjust width. Double-click to reset.");
        dialog.appendChild(resizeHandle);

        var liveRegion = document.createElement("div");
        liveRegion.className = "nb-advisor-sr-live";
        liveRegion.setAttribute("aria-live", "polite");
        dialog.appendChild(liveRegion);

        var header = document.createElement("header");
        header.className = "nb-advisor-header";

        var titleWrap = document.createElement("div");
        titleWrap.className = "nb-advisor-title-wrap";
        var h1 = document.createElement("h1");
        h1.id = "nb-advisor-title";
        h1.className = "nb-advisor-title";
        h1.textContent = "✨ Nubenetes AI Architect";
        var sub = document.createElement("p");
        sub.className = "nb-advisor-subtitle";
        sub.textContent = "English by default · Understands any language · Verified V2 catalog";
        titleWrap.appendChild(h1);
        titleWrap.appendChild(sub);

        var actions = document.createElement("div");
        actions.className = "nb-advisor-header-actions";
        var statusPill = document.createElement("span");
        statusPill.id = "nb-advisor-status-pill";
        statusPill.className = "nb-advisor-status-pill";
        actions.appendChild(statusPill);

        var newBtn = document.createElement("button");
        newBtn.type = "button";
        newBtn.id = "nb-advisor-new-btn";
        newBtn.className = "nb-advisor-new-btn";
        newBtn.hidden = true;
        newBtn.setAttribute("aria-label", "Start a new conversation");
        newBtn.textContent = "↺ New";
        newBtn.addEventListener("click", resetConversation);
        actions.appendChild(newBtn);

        var expandBtn = document.createElement("button");
        expandBtn.type = "button";
        expandBtn.id = "nb-advisor-expand-btn";
        expandBtn.className = "nb-advisor-expand-btn";
        expandBtn.setAttribute("aria-pressed", "false");
        expandBtn.setAttribute("aria-label", "Expand AI Architect into 2-column Studio view");
        expandBtn.textContent = "⤢ Studio";
        expandBtn.addEventListener("click", toggleExpanded);
        actions.appendChild(expandBtn);

        var settingsBtn = document.createElement("button");
        settingsBtn.type = "button";
        settingsBtn.id = "nb-advisor-settings-btn";
        settingsBtn.className = "nb-advisor-icon-btn";
        settingsBtn.setAttribute("aria-label", "Advisor settings");
        settingsBtn.setAttribute("aria-expanded", "false");
        settingsBtn.textContent = "⚙️";
        actions.appendChild(settingsBtn);

        var closeBtn = document.createElement("button");
        closeBtn.type = "button";
        closeBtn.id = "nb-advisor-close";
        closeBtn.className = "nb-advisor-icon-btn";
        closeBtn.setAttribute("aria-label", "Close AI Architect Advisor");
        closeBtn.textContent = "✕";
        actions.appendChild(closeBtn);

        header.appendChild(titleWrap);
        header.appendChild(actions);
        dialog.appendChild(header);

        // Settings panel (collapsible)
        var settingsPanel = document.createElement("div");
        settingsPanel.className = "nb-advisor-settings";
        settingsPanel.hidden = true;

        var byokLabel = document.createElement("label");
        byokLabel.textContent = "Optional BYOK Gemini API Key (stored only in your browser):";
        var byokInput = document.createElement("input");
        byokInput.type = "password";
        byokInput.placeholder = "AIza... (optional — leave empty to use Nubenetes AI)";
        byokInput.value = getByokKey();
        byokLabel.appendChild(byokInput);
        settingsPanel.appendChild(byokLabel);

        var sBtnRow = document.createElement("div");
        sBtnRow.className = "nb-advisor-settings-actions";
        var saveBtn = document.createElement("button");
        saveBtn.type = "button";
        saveBtn.className = "nb-advisor-handoff-btn is-primary";
        saveBtn.textContent = "Save Locally";
        saveBtn.addEventListener("click", function () {
            safeStorageSet("nb_advisor_byok", byokInput.value.trim());
            setStatusPill(resolveActiveMode());
            settingsPanel.hidden = true;
            settingsBtn.setAttribute("aria-expanded", "false");
        });
        var clearKeyBtn = document.createElement("button");
        clearKeyBtn.type = "button";
        clearKeyBtn.className = "nb-advisor-handoff-btn";
        clearKeyBtn.textContent = "Clear Key";
        clearKeyBtn.addEventListener("click", function () {
            byokInput.value = "";
            safeStorageSet("nb_advisor_byok", "");
            setStatusPill(resolveActiveMode());
            settingsPanel.hidden = true;
            settingsBtn.setAttribute("aria-expanded", "false");
        });
        var clearBtn = document.createElement("button");
        clearBtn.type = "button";
        clearBtn.className = "nb-advisor-handoff-btn";
        clearBtn.textContent = "Clear Conversation";
        clearBtn.addEventListener("click", function () {
            resetConversation();
            settingsPanel.hidden = true;
            settingsBtn.setAttribute("aria-expanded", "false");
        });
        sBtnRow.appendChild(saveBtn);
        sBtnRow.appendChild(clearKeyBtn);
        sBtnRow.appendChild(clearBtn);
        settingsPanel.appendChild(sBtnRow);
        dialog.appendChild(settingsPanel);

        // Architect Guardrail Filters Toolbar
        var toolbar = document.createElement("div");
        toolbar.className = "nb-advisor-filters";
        toolbar.setAttribute("role", "toolbar");
        toolbar.setAttribute("aria-label", "Architect recommendation filters");
        var _advCurY = new Date().getFullYear();
        var filterDefs = [
            { key: "boostPage", label: "📍 Current Page" },
            { key: "prodOnly", label: "🏆 Production-Ready" },
            { key: "fossOnly", label: "⚖️ Permissive FOSS" },
            { key: "cncfOnly", label: "☸️ CNCF Only" },
            { key: "freshOnly", label: "🆕 " + (_advCurY - 2) + "–" + _advCurY + " Fresh" }
        ];
        var filterBtns = {};
        filterDefs.forEach(function (fd) {
            var fb = document.createElement("button");
            fb.type = "button";
            fb.className = "nb-advisor-filter-btn";
            fb.textContent = fd.label;
            fb.setAttribute("aria-pressed", state.filters[fd.key] ? "true" : "false");
            fb.addEventListener("click", function () {
                state.filters[fd.key] = !state.filters[fd.key];
                updateFilterButtons();
                if (state.lastQuery && !state.busy) {
                    submitQuery(state.lastQuery);
                }
            });
            filterBtns[fd.key] = fb;
            toolbar.appendChild(fb);
        });
        dialog.appendChild(toolbar);

        // Messages area
        var messages = document.createElement("div");
        messages.className = "nb-advisor-messages";
        messages.setAttribute("aria-live", "polite");
        messages.addEventListener("scroll", function () {
            var near = isNearBottom(messages);
            state.autoScroll = near;
            if (near && state.els.scrollBtn) state.els.scrollBtn.hidden = true;
        });
        dialog.appendChild(messages);

        var scrollBtn = document.createElement("button");
        scrollBtn.type = "button";
        scrollBtn.id = "nb-advisor-scroll-bottom";
        scrollBtn.className = "nb-advisor-scroll-btn";
        scrollBtn.hidden = true;
        scrollBtn.textContent = "↓ " + (LANG_LABELS.en.jumpLatest || "Latest");
        scrollBtn.addEventListener("click", function () {
            scrollMessagesIfAllowed(true);
        });
        dialog.appendChild(scrollBtn);

        // Form composer (multi-line textarea: Enter sends, Shift+Enter newline)
        var form = document.createElement("form");
        form.className = "nb-advisor-composer";
        var input = document.createElement("textarea");
        input.id = "nb-advisor-input";
        input.className = "nb-advisor-input";
        input.rows = 1;
        input.maxLength = 500;
        input.placeholder = "Describe your goal in English or any language… (Enter to ask · Shift+Enter newline)";
        input.setAttribute("aria-label", "Ask Nubenetes AI Architect Advisor");
        input.addEventListener("input", function () { autoSizeComposer(input); });
        input.addEventListener("keydown", function (e) {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                submitQuery(input.value);
            }
        });
        var stopBtn = document.createElement("button");
        stopBtn.type = "button";
        stopBtn.id = "nb-advisor-stop-btn";
        stopBtn.className = "nb-advisor-stop-btn";
        stopBtn.hidden = true;
        stopBtn.setAttribute("aria-label", "Stop generating response");
        stopBtn.textContent = "⏹ Stop";
        stopBtn.addEventListener("click", function () {
            if (state.abortCtrl && typeof state.abortCtrl.abort === "function") {
                state.abortCtrl.abort();
            }
        });
        var sendBtn = document.createElement("button");
        sendBtn.type = "submit";
        sendBtn.className = "nb-advisor-send-btn";
        sendBtn.textContent = "Ask";
        form.appendChild(input);
        form.appendChild(stopBtn);
        form.appendChild(sendBtn);
        form.addEventListener("submit", function (e) {
            e.preventDefault();
            submitQuery(input.value);
        });
        dialog.appendChild(form);

        // Footer FinOps note
        var footer = document.createElement("footer");
        footer.className = "nb-advisor-footer";
        var footNote = document.createElement("span");
        footNote.textContent = "Zero hallucinations · Zero ads · Grounded exclusively in Nubenetes V2 verified links, CNCF statuses & SVG blueprints. ";
        var mcpLink = document.createElement("a");
        mcpLink.className = "nb-advisor-mcp-link";
        mcpLink.href = "/explore/#connect-mcp";
        mcpLink.textContent = "🔌 Free IDE MCP Server →";
        footer.appendChild(footNote);
        footer.appendChild(mcpLink);
        dialog.appendChild(footer);

        // Events
        closeBtn.addEventListener("click", function () { dialog.close(); });
        dialog.addEventListener("close", function () {
            if (dialog.style) {
                dialog.style.removeProperty("--nb-advisor-vvh");
                dialog.style.removeProperty("top");
            }
        });
        if (typeof window !== "undefined") {
            window.addEventListener("resize", syncMobileVisualViewport);
            if (window.visualViewport && typeof window.visualViewport.addEventListener === "function") {
                window.visualViewport.addEventListener("resize", syncMobileVisualViewport);
                window.visualViewport.addEventListener("scroll", syncMobileVisualViewport);
            }
        }
        settingsBtn.addEventListener("click", function () {
            var nextHidden = !settingsPanel.hidden;
            settingsPanel.hidden = nextHidden;
            settingsBtn.setAttribute("aria-expanded", nextHidden ? "false" : "true");
        });

        // Mandatory light-dismiss fallback for browsers without closedBy support (Safari)
        if (!("closedBy" in HTMLDialogElement.prototype)) {
            dialog.addEventListener("click", function (event) {
                if (event.target !== dialog) return;
                var rect = dialog.getBoundingClientRect();
                var inside = (
                    rect.top <= event.clientY &&
                    event.clientY <= rect.top + rect.height &&
                    rect.left <= event.clientX &&
                    event.clientX <= rect.left + rect.width
                );
                if (!inside) dialog.close();
            });
        }

        // Drag-to-resize & keyboard resize on the left edge handle
        var dragState = { active: false, startX: 0, startW: 0 };
        resizeHandle.addEventListener("pointerdown", function (event) {
            if (event.button !== 0 || state.expanded) return;
            dragState.active = true;
            dragState.startX = event.clientX;
            dragState.startW = dialog.getBoundingClientRect().width;
            resizeHandle.classList.add("is-dragging");
            if (typeof resizeHandle.setPointerCapture === "function") {
                try { resizeHandle.setPointerCapture(event.pointerId); } catch (_) {}
            }
        });
        resizeHandle.addEventListener("pointermove", function (event) {
            if (!dragState.active) return;
            var delta = dragState.startX - event.clientX;
            applyPanelWidth(dragState.startW + delta, false);
        });
        var endDrag = function () {
            if (!dragState.active) return;
            dragState.active = false;
            resizeHandle.classList.remove("is-dragging");
            if (state.customWidth) safeStorageSet("nb_advisor_width", String(state.customWidth));
        };
        resizeHandle.addEventListener("lostpointercapture", endDrag);
        resizeHandle.addEventListener("pointerup", endDrag);
        resizeHandle.addEventListener("pointercancel", endDrag);
        resizeHandle.addEventListener("dblclick", function () {
            applyPanelWidth(0, true);
            announceLive("Panel width reset to default.");
        });
        resizeHandle.addEventListener("keydown", function (event) {
            if (state.expanded) return;
            if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
                event.preventDefault();
                var curW = state.customWidth || dialog.getBoundingClientRect().width || 736;
                var nextW = curW + (event.key === "ArrowLeft" ? 32 : -32);
                applyPanelWidth(nextW, true);
            }
        });

        document.body.appendChild(dialog);
        state.dialog = dialog;
        state.els = {
            statusPill: statusPill,
            newBtn: newBtn,
            expandBtn: expandBtn,
            liveRegion: liveRegion,
            settingsBtn: settingsBtn,
            settingsPanel: settingsPanel,
            filterBtns: filterBtns,
            messages: messages,
            scrollBtn: scrollBtn,
            input: input,
            stopBtn: stopBtn,
            sendBtn: sendBtn
        };
        var savedW = parseInt(safeStorageGet("nb_advisor_width"), 10);
        if (Number.isFinite(savedW) && savedW >= 480) applyPanelWidth(savedW, false);
        if (safeStorageGet("nb_advisor_expanded") === "1") setExpandedMode(true, false);
        setStatusPill(resolveActiveMode());
        syncPageContext();
        if (!restoreSessionIfPresent()) {
            renderWelcomeIfEmpty();
        }
        return dialog;
    }

    function syncPageContext() {
        var prevSlug = state.pageSlug;
        state.pageSlug = detectPageSlug();
        updateFilterButtons();
        if (state.els.messages && state.history.length === 0 && prevSlug !== state.pageSlug) {
            renderWelcomeIfEmpty();
        }
    }

    function open(opts) {
        var options = opts || {};
        var dialog = ensureDialogBuilt();
        syncPageContext();
        if (options.expand) setExpandedMode(true, false);
        setStatusPill(resolveActiveMode());
        if (!dialog.open && typeof dialog.showModal === "function") {
            dialog.showModal();
        }
        syncMobileVisualViewport();
        loadAdvisorIndex().catch(function () {});
        if (options.query) {
            if (state.els.input) state.els.input.value = options.query;
            if (options.autoSubmit) submitQuery(options.query);
        } else if (!isCoarseOrMobileViewport() && state.els.input && typeof state.els.input.focus === "function") {
            state.els.input.focus();
        }
    }

    function close() {
        if (state.dialog && state.dialog.open && typeof state.dialog.close === "function") {
            state.dialog.close();
        }
    }

    window.NubenetesAdvisor = {
        open: open,
        close: close,
        toggleExpanded: toggleExpanded,
        syncPageContext: syncPageContext,
        _retrieveContextForTest: retrieveFromIndex,
        _detectLanguageForTest: detectQueryLanguage,
        _renderSafeMarkdownForTest: renderSafeMarkdownInto,
        _applyGuardrailFiltersForTest: applyGuardrailFilters,
        _extractFollowupsForTest: extractDynamicFollowups,
        _extractQueryYearBoundsForTest: extractQueryYearBounds
    };
})();

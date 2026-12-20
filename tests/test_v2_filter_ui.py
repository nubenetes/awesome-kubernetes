import datetime
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILTER_JS = ROOT / "docs" / "static" / "v2_filter.js"
ELITE_CSS = ROOT / "docs" / "static" / "v2_elite.css"


class TestV2FilterUI(unittest.TestCase):
    def _run_node_harness(self, script_body: str) -> dict:
        full_js = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

class ClassList {
  constructor(el) { this.el = el; this._set = new Set(); }
  _syncFromAttr(val) {
    this._set = new Set((val || "").split(/\s+/).filter(Boolean));
  }
  _syncToAttr() {
    this.el._attrs["class"] = Array.from(this._set).join(" ");
  }
  add(...names) { names.forEach(n => n && this._set.add(n)); this._syncToAttr(); }
  remove(...names) { names.forEach(n => this._set.delete(n)); this._syncToAttr(); }
  contains(n) { return this._set.has(n); }
  toggle(n, force) {
    if (force === undefined) {
      if (this._set.has(n)) { this._set.delete(n); this._syncToAttr(); return false; }
      this._set.add(n); this._syncToAttr(); return true;
    }
    if (force) this._set.add(n); else this._set.delete(n);
    this._syncToAttr();
    return Boolean(force);
  }
}

function decodeHtml(s) {
  return String(s)
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&times;/g, "×");
}

class MockElement {
  constructor(tagName, ownerDocument = null) {
    this.tagName = tagName.toUpperCase();
    this.ownerDocument = ownerDocument;
    this.parentElement = null;
    this.parentNode = null;
    this.children = [];
    this.childNodes = [];
    this._attrs = {};
    this.dataset = {};
    this.style = {};
    this.classList = new ClassList(this);
    this._listeners = {};
    this.hidden = false;
    this.open = false;
    this.tabIndex = 0;
    this.value = "";
    this._text = null;
  }
  get id() { return this._attrs.id || ""; }
  set id(v) { this._attrs.id = String(v); }
  get className() { return this._attrs["class"] || ""; }
  set className(v) { this._attrs["class"] = String(v); this.classList._syncFromAttr(v); }
  setAttribute(k, v) {
    const str = String(v);
    this._attrs[k] = str;
    if (k === "class") this.classList._syncFromAttr(str);
    if (k === "hidden") this.hidden = true;
    if (k === "value") this.value = str;
    if (k.startsWith("data-")) {
      const camel = k.slice(5).replace(/-([a-z])/g, (_, c) => c.toUpperCase());
      this.dataset[camel] = str;
    }
  }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this._attrs, k) ? this._attrs[k] : null; }
  removeAttribute(k) {
    delete this._attrs[k];
    if (k === "hidden") this.hidden = false;
  }
  appendChild(child) {
    if (!child) return child;
    if (child.parentNode) child.parentNode.removeChild(child);
    child.parentNode = this;
    child.parentElement = this;
    this.childNodes.push(child);
    if (child.nodeType !== 3) this.children.push(child);
    return child;
  }
  removeChild(child) {
    this.childNodes = this.childNodes.filter(c => c !== child);
    this.children = this.children.filter(c => c !== child);
    if (child.parentNode === this) { child.parentNode = null; child.parentElement = null; }
    return child;
  }
  remove() {
    if (this.parentNode) this.parentNode.removeChild(this);
  }
  insertBefore(newNode, refNode) {
    if (!refNode) return this.appendChild(newNode);
    if (newNode.parentNode) newNode.parentNode.removeChild(newNode);
    const cnIdx = this.childNodes.indexOf(refNode);
    if (cnIdx === -1) return this.appendChild(newNode);
    newNode.parentNode = this;
    newNode.parentElement = this;
    this.childNodes.splice(cnIdx, 0, newNode);
    if (newNode.nodeType !== 3) {
      const cIdx = this.children.indexOf(refNode);
      if (cIdx === -1) this.children.push(newNode);
      else this.children.splice(cIdx, 0, newNode);
    }
    return newNode;
  }
  replaceChildren(...nodes) {
    this.childNodes.forEach(c => { c.parentNode = null; c.parentElement = null; });
    this.childNodes = [];
    this.children = [];
    nodes.forEach(n => this.appendChild(n));
  }
  get firstChild() { return this.childNodes[0] || null; }
  get nextSibling() {
    if (!this.parentNode) return null;
    const idx = this.parentNode.childNodes.indexOf(this);
    return idx >= 0 ? (this.parentNode.childNodes[idx + 1] || null) : null;
  }
  get nextElementSibling() {
    if (!this.parentNode) return null;
    const idx = this.parentNode.children.indexOf(this);
    return idx >= 0 ? (this.parentNode.children[idx + 1] || null) : null;
  }
  get previousElementSibling() {
    if (!this.parentNode) return null;
    const idx = this.parentNode.children.indexOf(this);
    return idx > 0 ? this.parentNode.children[idx - 1] : null;
  }
  get textContent() {
    if (this._text !== null && this.childNodes.length === 0) return this._text;
    return this.childNodes.map(c => c.nodeType === 3 ? c.data : c.textContent).join("");
  }
  set textContent(v) {
    this.childNodes = [];
    this.children = [];
    this._text = String(v);
    if (v !== "") {
      this.childNodes.push({ nodeType: 3, data: String(v), parentNode: this });
    }
  }
  set innerHTML(html) {
    this.childNodes = [];
    this.children = [];
    this._text = null;
    parseHtmlInto(html, this, this.ownerDocument);
  }
  cloneNode(deep) {
    const c = new MockElement(this.tagName, this.ownerDocument);
    c._attrs = { ...this._attrs };
    c.dataset = { ...this.dataset };
    c.classList._syncFromAttr(c._attrs["class"] || "");
    c.hidden = this.hidden;
    c.open = this.open;
    c.value = this.value;
    if (deep) {
      this.childNodes.forEach(ch => {
        if (ch.nodeType === 3) {
          c.childNodes.push({ nodeType: 3, data: ch.data, parentNode: c });
        } else {
          c.appendChild(ch.cloneNode(true));
        }
      });
    }
    return c;
  }
  addEventListener(type, fn) {
    if (!this._listeners[type]) this._listeners[type] = [];
    this._listeners[type].push(fn);
  }
  dispatchEvent(evt) {
    evt.target = evt.target || this;
    evt.preventDefault = evt.preventDefault || (() => { evt.defaultPrevented = true; });
    const list = this._listeners[evt.type] || [];
    for (const fn of list) fn.call(this, evt);
    if (evt.type === "focusin" && this.parentElement) {
      this.parentElement.dispatchEvent(evt);
    }
    if (evt.type === "keydown" && evt.bubbles !== false && this.parentElement) {
      this.parentElement.dispatchEvent(evt);
    }
  }
  click() {
    this.dispatchEvent({ type: "click", target: this });
  }
  focus() {
    if (this.ownerDocument) this.ownerDocument.activeElement = this;
    this.dispatchEvent({ type: "focusin", target: this });
  }
  select() {}
  scrollIntoView() {}
  matches(selector) {
    return selector.split(",").some(part => matchSingleCompound(this, part.trim()));
  }
  closest(selector) {
    let cur = this;
    while (cur && cur.tagName) {
      if (cur.matches(selector)) return cur;
      cur = cur.parentElement;
    }
    return null;
  }
  querySelectorAll(selector) {
    const out = [];
    const parts = selector.split(",").map(s => s.trim()).filter(Boolean);
    function walk(node) {
      for (const ch of node.children) {
        if (parts.some(p => matchSelector(ch, p, node))) {
          if (!out.includes(ch)) out.push(ch);
        }
        walk(ch);
      }
    }
    walk(this);
    return out;
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
}

function matchSingleCompound(el, comp) {
  if (!el || !el.tagName) return false;
  let rest = comp;
  const tagMatch = rest.match(/^[a-zA-Z0-9-]+/);
  if (tagMatch) {
    if (el.tagName !== tagMatch[0].toUpperCase()) return false;
    rest = rest.slice(tagMatch[0].length);
  }
  const attrRe = /\[([a-zA-Z0-9_-]+)(?:=['"]?([^'"\]]*)['"]?)?\]/g;
  let am;
  while ((am = attrRe.exec(rest)) !== null) {
    const val = el.getAttribute(am[1]);
    if (am[2] === undefined) {
      if (val === null) return false;
    } else if (val !== am[2]) return false;
  }
  rest = rest.replace(attrRe, "");
  const idRe = /#([a-zA-Z0-9_-]+)/g;
  let im;
  while ((im = idRe.exec(rest)) !== null) {
    if (el.id !== im[1]) return false;
  }
  rest = rest.replace(idRe, "");
  const clsRe = /\.([a-zA-Z0-9_-]+)/g;
  let cm;
  while ((cm = clsRe.exec(rest)) !== null) {
    if (!el.classList.contains(cm[1])) return false;
  }
  return true;
}

function splitDescendant(sel) {
  const parts = [];
  let buf = "";
  let inBracket = false;
  for (let i = 0; i < sel.length; i++) {
    const ch = sel[i];
    if (ch === "[") inBracket = true;
    else if (ch === "]") inBracket = false;
    if (!inBracket && /\s/.test(ch)) {
      if (buf) { parts.push(buf); buf = ""; }
    } else {
      buf += ch;
    }
  }
  if (buf) parts.push(buf);
  return parts;
}

function matchSelector(el, sel, root) {
  if (sel.includes(">")) {
    const [pSel, cSel] = sel.split(">").map(s => s.trim());
    return matchSingleCompound(el, cSel) && el.parentElement && matchSingleCompound(el.parentElement, pSel);
  }
  const chain = splitDescendant(sel);
  if (chain.length > 1) {
    if (!matchSingleCompound(el, chain[chain.length - 1])) return false;
    let cur = el.parentElement;
    for (let i = chain.length - 2; i >= 0; i--) {
      while (cur && cur !== root && !matchSingleCompound(cur, chain[i])) {
        cur = cur.parentElement;
      }
      if (!cur || !matchSingleCompound(cur, chain[i])) return false;
      cur = cur.parentElement;
    }
    return true;
  }
  return matchSingleCompound(el, sel);
}

const VOID_TAGS = new Set(["input", "img", "br", "hr", "meta", "link"]);
function parseHtmlInto(html, root, doc) {
  const stack = [root];
  const tokenRe = /<!--[\s\S]*?-->|<\/([a-zA-Z0-9-]+)\s*>|<([a-zA-Z0-9-]+)([^>]*?)(\/?)>|([^<]+)/g;
  let m;
  while ((m = tokenRe.exec(html)) !== null) {
    const cur = stack[stack.length - 1];
    if (m[1]) {
      const closeTag = m[1].toUpperCase();
      for (let i = stack.length - 1; i > 0; i--) {
        if (stack[i].tagName === closeTag) { stack.length = i; break; }
      }
    } else if (m[2]) {
      const tag = m[2];
      const el = new MockElement(tag, doc);
      const attrStr = m[3] || "";
      const selfClose = Boolean(m[4]) || VOID_TAGS.has(tag.toLowerCase());
      const attrRe = /([a-zA-Z0-9_:-]+)(?:="([^"]*)"|='([^']*)'|=([^\s>]+))?/g;
      let am;
      while ((am = attrRe.exec(attrStr)) !== null) {
        const k = am[1];
        const v = am[2] !== undefined ? am[2] : (am[3] !== undefined ? am[3] : (am[4] !== undefined ? am[4] : ""));
        el.setAttribute(k, decodeHtml(v));
      }
      cur.appendChild(el);
      if (!selfClose) stack.push(el);
    } else if (m[5]) {
      const txt = decodeHtml(m[5]);
      if (txt) cur.childNodes.push({ nodeType: 3, data: txt, parentNode: cur });
    }
  }
}

function createEnv(urlStr, contentHtml) {
  let domReadyCb = null;
  const urlObj = new URL(urlStr);
  const doc = {
    activeElement: null,
    head: new MockElement("head"),
    body: new MockElement("body"),
    createElement(tag) { return new MockElement(tag, doc); },
    createTextNode(t) { return { nodeType: 3, data: String(t), parentNode: null }; },
    addEventListener(type, fn) { if (type === "DOMContentLoaded") domReadyCb = fn; },
    querySelector(sel) { return doc.body.querySelector(sel); },
    querySelectorAll(sel) { return doc.body.querySelectorAll(sel); },
    getElementById(id) { return doc.body.querySelector("#" + id); }
  };
  doc.head.ownerDocument = doc;
  doc.body.ownerDocument = doc;
  const content = new MockElement("div", doc);
  content.className = "md-content__inner";
  parseHtmlInto(contentHtml, content, doc);
  doc.body.appendChild(content);

  const history = {
    lastUrl: urlObj.pathname + urlObj.search + urlObj.hash,
    replaceState(_s, _t, u) {
      history.lastUrl = u;
      const next = new URL(u, urlObj.origin);
      loc.pathname = next.pathname;
      loc.search = next.search;
      loc.hash = next.hash;
      loc.href = next.href;
    }
  };
  const loc = {
    href: urlObj.href,
    origin: urlObj.origin,
    pathname: urlObj.pathname,
    search: urlObj.search,
    hash: urlObj.hash
  };
  const win = {
    location: loc,
    history,
    addEventListener() {},
    getComputedStyle() { return { direction: "ltr" }; },
    requestAnimationFrame(fn) { fn(); }
  };
  function MockHTMLElement() {}
  MockHTMLElement.prototype = {};
  const ctx = {
    window: win,
    document: doc,
    HTMLElement: MockHTMLElement,
    URL,
    URLSearchParams,
    console,
    setTimeout: (fn) => { fn(); return 1; },
    clearTimeout: () => {}
  };
  vm.createContext(ctx);
  const src = fs.readFileSync(PROCESS_FILTER_JS, "utf8");
  vm.runInContext(src, ctx);
  if (domReadyCb) domReadyCb();
  return { doc, win, history, content };
}

const PROCESS_FILTER_JS = """ + json.dumps(str(FILTER_JS)) + r""";
const result = (function() {
""" + script_body + r"""
})();
console.log(JSON.stringify(result));
"""
        proc = subprocess.run(
            ["node", "-e", full_js],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            self.fail(f"Node test harness failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        return json.loads(proc.stdout.strip())

    def test_node_syntax_check(self):
        proc = subprocess.run(
            ["node", "--check", str(FILTER_JS)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_resource_page_faceted_filter_search_sort_flatten_and_keyboard(self):
        year = datetime.datetime.now().year
        fresh_label = f"Fresh ({year - 1}–{year})"
        html = f"""
        <h1>Kubernetes</h1>
        <h2>Section Alpha</h2>
        <ul>
          <li><strong>({year})</strong> <a href="https://github.com/org/alpha">Microsoft Azure SRE Agent MCP</a> <span class="md-tag">⭐ 14.3k</span> <span class="md-tag">[EMERGING]</span> 🌟🌟🌟</li>
          <li><strong>({year - 5})</strong> <a href="https://kubernetes.io/docs/concepts/">Kubernetes Official Docs</a> <span class="md-tag">[DE FACTO STANDARD]</span> <span class="md-tag">[SPANISH CONTENT]</span> 🌟🌟🌟🌟🌟</li>
        </ul>
        <h2>Section Beta</h2>
        <ul>
          <li><strong>({year - 1})</strong> <a href="https://github.com/org/beta">Beta High Stars Repo</a> <span class="md-tag">⭐ 95000</span> <span class="md-tag">[DE FACTO STANDARD]</span> 🌟🌟🌟🌟</li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { doc, history, content } = createEnv(
              "https://nubenetes.com/kubernetes/?f=FRESH-2025-2026,SPANISH",
              """ + json.dumps(html) + """
            );
            const hasSelect = Boolean(content.querySelector(".v2-filter-container select"));
            const segBtns = content.querySelectorAll(".v2-seg-btn").map(b => b.textContent);
            const pillKeys = content.querySelectorAll(".v2-pill").map(p => p.getAttribute("data-filter"));
            const freshLabelText = content.querySelector('.v2-pill[data-filter="FRESH"] .v2-pill-label')?.textContent || "";
            const moreDrawer = content.querySelector("#v2-more-pills");
            const moreExpandedOnInit = moreDrawer ? !moreDrawer.hidden : false;
            const visibleAfterInit = content.querySelectorAll("ul > li").filter(li => !li.classList.contains("v2-filtered-hidden")).length;

            // Reset filters
            content.querySelector(".v2-reset-btn").click();
            const visibleAfterReset = content.querySelectorAll("ul > li").filter(li => !li.classList.contains("v2-filtered-hidden")).length;
            const moreCollapsedAfterReset = moreDrawer ? moreDrawer.hidden : true;

            // Multi-word non-contiguous search: "azure mcp"
            const search = content.querySelector("#v2-search-input");
            search.value = "azure mcp";
            search.dispatchEvent({ type: "input", target: search });
            const searchMatches = content.querySelectorAll("ul > li").filter(li => !li.classList.contains("v2-filtered-hidden")).length;

            // Clear search, test OR within maturity group (DE FACTO STANDARD + EMERGING)
            content.querySelector(".v2-search-clear").click();
            content.querySelector('.v2-pill[data-filter="DE FACTO STANDARD"]').click();
            content.querySelector('.v2-pill[data-filter="EMERGING"]').click();
            const orUnionCount = content.querySelectorAll("ul > li").filter(li => !li.classList.contains("v2-filtered-hidden")).length;

            // AND across groups: add GITHUB -> only Alpha + Beta
            content.querySelector('.v2-pill[data-filter="GITHUB"]').click();
            const andIntersectCount = content.querySelectorAll("ul > li").filter(li => !li.classList.contains("v2-filtered-hidden")).length;

            // Live disjunctive count on EMERGING should reflect GITHUB filter (1)
            const emergingLiveCount = content.querySelector('.v2-pill[data-filter="EMERGING"] .v2-pill-count').textContent;

            // Clear filters and test GitHub Stars sort + Flatten sections
            content.querySelector(".v2-reset-btn").click();
            const starsBtn = content.querySelector('.v2-seg-btn[data-sort="stars"]');
            starsBtn.click();
            const flatBtn = content.querySelector(".v2-flat-toggle");
            const flatBtnShown = !flatBtn.hidden;
            flatBtn.click();
            const flatItems = content.querySelectorAll(".v2-flat-results > li").map(li => li.textContent.trim());
            const flatUrl = history.lastUrl;

            // Restore grouped sections via Reset
            content.querySelector(".v2-reset-btn").click();
            const flatRemoved = !content.querySelector(".v2-flat-results-wrap");

            // Keyboard roving tabindex fallback
            const impactBtn = content.querySelector('.v2-seg-btn[data-sort="default"]');
            impactBtn.focus();
            impactBtn.dispatchEvent({ type: "keydown", key: "ArrowRight", bubbles: true });
            const focusedAfterRight = doc.activeElement ? doc.activeElement.getAttribute("data-sort") : null;

            return {
              hasSelect, segBtns, pillKeys, freshLabelText,
              moreExpandedOnInit, visibleAfterInit, visibleAfterReset, moreCollapsedAfterReset,
              searchMatches, orUnionCount, andIntersectCount, emergingLiveCount,
              flatBtnShown, flatItems, flatUrl, flatRemoved, focusedAfterRight
            };
            """
        )
        self.assertFalse(res["hasSelect"])
        self.assertEqual(res["segBtns"], ["Impact", "Newest", "GitHub Stars"])
        self.assertNotIn("RAG-OKF", res["pillKeys"])
        self.assertNotIn("SOVEREIGN-EU", res["pillKeys"])
        self.assertEqual(res["freshLabelText"], fresh_label)
        self.assertTrue(res["moreExpandedOnInit"])
        self.assertEqual(res["visibleAfterInit"], 0)  # FRESH AND SPANISH = 0
        self.assertEqual(res["visibleAfterReset"], 3)
        self.assertTrue(res["moreCollapsedAfterReset"])
        self.assertEqual(res["searchMatches"], 1)
        self.assertEqual(res["orUnionCount"], 3)
        self.assertEqual(res["andIntersectCount"], 2)
        self.assertEqual(res["emergingLiveCount"], "1")
        self.assertTrue(res["flatBtnShown"])
        self.assertIn("Beta High Stars Repo", res["flatItems"][0])
        self.assertIn("Section Beta", res["flatItems"][0])
        self.assertIn("Microsoft Azure SRE Agent MCP", res["flatItems"][1])
        self.assertIn("flat=1", res["flatUrl"])
        self.assertTrue(res["flatRemoved"])
        self.assertEqual(res["focusedAfterRight"], "newest")

    def test_video_page_facets_and_anchor_preserving_sort(self):
        html = """
        <h1>AI Agents and MCP</h1>
        <h2>Featured Tracks</h2>
        <div id="video-ext1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 External Talk (2024) (4:15) [SPANISH CONTENT]</summary>
          <div class="video-lazy-container" data-video-id="ext1"></div>
        </details>
        <div id="video-nub1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 ⭐ Nubenetes Deep Dive (2026) (18:30)</summary>
          <div class="video-lazy-container" data-video-id="nub1"></div>
        </details>
        <div id="video-pod1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 ⭐ Nubenetes Podcast (2025) (23:21)</summary>
          <div class="video-lazy-container" data-video-id="pod1"></div>
        </details>
        """
        res = self._run_node_harness(
            """
            const { content } = createEnv(
              "https://nubenetes.com/videos/ai-agents/",
              """ + json.dumps(html) + """
            );
            const segBtns = content.querySelectorAll(".v2-seg-btn").map(b => b.getAttribute("data-sort"));
            const pillKeys = content.querySelectorAll(".v2-pill").map(p => p.getAttribute("data-filter"));

            // Sort by Longest duration and verify paired .v2-video-anchor stays immediately before its details.note
            content.querySelector('.v2-seg-btn[data-sort="duration"]').click();
            const durationOrder = content.querySelectorAll("details.note").map(d => ({
              id: d.querySelector(".video-lazy-container").getAttribute("data-video-id"),
              prevId: d.previousElementSibling ? d.previousElementSibling.id : null
            }));

            // Sort by @nubenetes
            content.querySelector('.v2-seg-btn[data-sort="nubenetes"]').click();
            const nubOrder = content.querySelectorAll("details.note").map(d => ({
              id: d.querySelector(".video-lazy-container").getAttribute("data-video-id"),
              prevId: d.previousElementSibling ? d.previousElementSibling.id : null
            }));

            // Filter by PODCAST
            content.querySelector('.v2-pill[data-filter="PODCAST"]').click();
            const podcastVisible = content.querySelectorAll("details.note").filter(d => !d.classList.contains("v2-filtered-hidden")).length;
            const extAnchorHidden = content.querySelector("#video-ext1").classList.contains("v2-filtered-hidden");

            return { segBtns, pillKeys, durationOrder, nubOrder, podcastVisible, extAnchorHidden };
            """
        )
        self.assertEqual(res["segBtns"], ["default", "newest", "duration", "nubenetes"])
        self.assertIn("NUBENETES", res["pillKeys"])
        self.assertIn("PODCAST", res["pillKeys"])
        self.assertIn("SPANISH", res["pillKeys"])
        self.assertEqual(
            res["durationOrder"],
            [
                {"id": "pod1", "prevId": "video-pod1"},
                {"id": "nub1", "prevId": "video-nub1"},
                {"id": "ext1", "prevId": "video-ext1"},
            ],
        )
        self.assertEqual(res["nubOrder"][-1], {"id": "ext1", "prevId": "video-ext1"})
        self.assertEqual(res["podcastVisible"], 1)
        self.assertTrue(res["extAnchorHidden"])

    def test_css_and_js_compatibility_guards(self):
        css = ELITE_CSS.read_text(encoding="utf-8")
        for token in (
            ".v2-sort-select",
            ".video-shorts-grid",
            ".v2-segmented",
            ".v2-seg-btn[aria-pressed=\"true\"]",
            ".v2-more-pills",
            ".v2-flat-toggle",
            "@media (pointer: coarse)",
            "@media (forced-colors: active)",
        ):
            self.assertIn(token, css)

        js = FILTER_JS.read_text(encoding="utf-8")
        for token in (
            "openTargetVideoFromHash",
            "#video-",
            "initBlueprintGallery",
            "initLazyVideos",
            "focusgroup=\"toolbar wrap\"",
        ):
            self.assertIn(token, js)


if __name__ == "__main__":
    unittest.main()

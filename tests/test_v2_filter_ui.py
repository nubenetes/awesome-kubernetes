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
      let elRef = refNode;
      while (elRef && elRef.nodeType === 3) {
        const nextIdx = this.childNodes.indexOf(elRef) + 1;
        elRef = this.childNodes[nextIdx] || null;
      }
      const cIdx = elRef ? this.children.indexOf(elRef) : -1;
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
    if (evt.type === "click" && evt.bubbles !== false && this.parentElement) {
      this.parentElement.dispatchEvent(evt);
    }
  }
  click() {
    this.dispatchEvent({ type: "click", target: this });
  }
  showModal() {
    this.open = true;
    this._shownModal = true;
  }
  close() {
    this.open = false;
    this.dispatchEvent({ type: "close", target: this });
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

function createEnv(urlStr, contentHtml, opts) {
  const options = opts || {};
  let domReadyCb = null;
  const urlObj = new URL(urlStr);
  const doc = {
    activeElement: null,
    head: new MockElement("head"),
    body: new MockElement("body"),
    _listeners: {},
    createElement(tag) { return new MockElement(tag, doc); },
    createTextNode(t) { return { nodeType: 3, data: String(t), parentNode: null }; },
    addEventListener(type, fn) {
      if (type === "DOMContentLoaded") domReadyCb = fn;
      if (!doc._listeners[type]) doc._listeners[type] = [];
      doc._listeners[type].push(fn);
    },
    dispatchEvent(evt) {
      evt.preventDefault = evt.preventDefault || (() => { evt.defaultPrevented = true; });
      const list = doc._listeners[evt.type] || [];
      for (const fn of list) fn.call(doc, evt);
    },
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
  const store = {};
  const sessionStorageMock = {
    getItem(k) { return Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null; },
    setItem(k, v) { store[k] = String(v); },
    _raw: store
  };
  const copied = [];
  const navigatorMock = options.disableClipboard ? {} : {
    clipboard: {
      writeText(txt) {
        copied.push(String(txt));
        return Promise.resolve();
      }
    }
  };
  const fetchCalls = [];
  const fetchMock = options.apiIndex ? (url) => {
    fetchCalls.push(String(url));
    return Promise.resolve({
      ok: true,
      json() { return Promise.resolve(options.apiIndex); }
    });
  } : undefined;
  const win = {
    location: loc,
    history,
    navigator: navigatorMock,
    addEventListener(type, fn) {
      if (!win._listeners) win._listeners = {};
      if (!win._listeners[type]) win._listeners[type] = [];
      win._listeners[type].push(fn);
    },
    dispatchEvent(evt) {
      const list = (win._listeners && win._listeners[evt.type]) || [];
      for (const fn of list) fn.call(win, evt);
    },
    getComputedStyle() { return { direction: "ltr" }; },
    requestAnimationFrame(fn) { fn(); }
  };
  if (fetchMock) win.fetch = fetchMock;
  function MockHTMLElement() {}
  MockHTMLElement.prototype = {};
  function MockEvent(type, init) {
    this.type = type;
    this.bubbles = Boolean(init && init.bubbles);
  }
  const ctx = {
    window: win,
    document: doc,
    HTMLElement: MockHTMLElement,
    Event: MockEvent,
    navigator: navigatorMock,
    sessionStorage: sessionStorageMock,
    fetch: fetchMock,
    URL,
    URLSearchParams,
    Promise,
    console,
    setTimeout: options.deferTimers ? (() => 1) : ((fn) => { fn(); return 1; }),
    clearTimeout: () => {},
    requestAnimationFrame: (fn) => { fn(); return 1; }
  };
  vm.createContext(ctx);
  const src = fs.readFileSync(PROCESS_FILTER_JS, "utf8");
  vm.runInContext(src, ctx);
  if (domReadyCb) domReadyCb();
  return { doc, win, history, content, copied, fetchCalls, sessionStorage: sessionStorageMock };
}

const PROCESS_FILTER_JS = """ + json.dumps(str(FILTER_JS)) + r""";
const result = (function() {
""" + script_body + r"""
})();
if (result && typeof result.then === "function") {
  result.then(
    r => console.log(JSON.stringify(r)),
    err => { console.error(err); process.exit(1); }
  );
} else {
  console.log(JSON.stringify(result));
}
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
        fresh_label = f"Fresh ({year - 2}–{year})"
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

    def test_blueprint_isolation_with_resources_start_marker(self):
        year = datetime.datetime.now().year
        html = f"""
        <h1>Kubernetes</h1>
        <h2 id="bp-heading">Architectural Blueprint: Pod Lifecycle</h2>
        <ul>
          <li><a href="https://kubernetes.io/docs/">Blueprint Bullet Should Never Be Filtered</a></li>
        </ul>
        <div id="curated-resources" class="v2-resources-start"></div>
        <h2>Ecosystem Tools</h2>
        <ul>
          <li><strong>({year})</strong> <a href="https://github.com/cilium/cilium">Cilium eBPF</a> <span class="md-tag">[DE FACTO STANDARD]</span> <span class="md-tag">⭐ 26k</span></li>
          <li><strong>({year - 1})</strong> <a href="https://github.com/fluxcd/flux2">Flux GitOps</a> <span class="md-tag">[CNCF GRADUATED]</span> <span class="md-tag">⭐ 7.5k</span></li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { content } = createEnv(
              "https://nubenetes.com/kubernetes/",
              """ + json.dumps(html) + """
            );
            const marker = content.querySelector(".v2-resources-start");
            const filterAfterMarker = marker.nextElementSibling && marker.nextElementSibling.classList.contains("v2-filter-container");
            const totalText = content.querySelector(".v2-total-count").textContent;
            const search = content.querySelector("#v2-search-input");
            search.value = "cilium";
            search.dispatchEvent({ type: "input", target: search });
            const bpHeadingHidden = content.querySelector("#bp-heading").classList.contains("v2-filtered-hidden");
            const bpLiHidden = content.querySelector("ul > li").classList.contains("v2-filtered-hidden");
            const visibleCount = content.querySelector(".v2-visible-count").textContent;
            return { filterAfterMarker, totalText, bpHeadingHidden, bpLiHidden, visibleCount };
            """
        )
        self.assertTrue(res["filterAfterMarker"])
        self.assertEqual(res["totalText"], "2")
        self.assertFalse(res["bpHeadingHidden"])
        self.assertFalse(res["bpLiHidden"])
        self.assertEqual(res["visibleCount"], "1")

    def test_blueprint_gallery_multiselect_facets_and_lightbox(self):
        html = """
        <h1>Visual Architecture Blueprints Gallery</h1>
        <div class="nb-bp-gallery">
          <div class="nb-bp-gallery-controls">
            <input id="nb-bp-search" type="search" />
            <select id="nb-bp-track"><option value="all" selected>All</option></select>
            <div class="nb-bp-pill-row">
              <button type="button" class="nb-bp-pill active" data-bp-filter="all" data-bp-group="all" aria-pressed="true"><span class="v2-pill-label">All</span><span class="v2-pill-count">3</span></button>
              <button type="button" class="nb-bp-pill" data-bp-filter="Azure" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">Azure</span><span class="v2-pill-count">2</span></button>
              <button type="button" class="nb-bp-pill" data-bp-filter="AWS" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">AWS</span><span class="v2-pill-count">1</span></button>
              <button type="button" class="nb-bp-pill" data-bp-filter="Security &amp; Governance" data-bp-group="role" aria-pressed="false"><span class="v2-pill-label">Security</span><span class="v2-pill-count">2</span></button>
            </div>
            <strong id="nb-bp-visible">3</strong>
            <button type="button" id="nb-bp-reset" hidden>Reset</button>
          </div>
          <section class="nb-bp-track-section" data-track-section="1">
            <article class="nb-bp-card" data-track="1" data-tags="Azure|Security &amp; Governance" data-svgs="/images/a.svg|/images/b.svg" data-bp-title="Azure Sec" data-deep-url="/azure/" data-search="azure sec">
              <a class="nb-bp-card__visual" href="/images/a.svg"><img src="/images/a.svg" alt="Azure Sec" /></a>
              <h3 class="nb-bp-card__title">Azure Sec</h3>
            </article>
            <article class="nb-bp-card" data-track="1" data-tags="Azure|Platform &amp; IaC" data-svgs="/images/c.svg" data-bp-title="Azure IaC" data-deep-url="/terraform/" data-search="azure iac">
              <a class="nb-bp-card__visual" href="/images/c.svg"><img src="/images/c.svg" alt="Azure IaC" /></a>
            </article>
            <article class="nb-bp-card" data-track="1" data-tags="AWS|Security &amp; Governance" data-svgs="/images/d.svg" data-bp-title="AWS Sec" data-deep-url="/aws/" data-search="aws sec">
              <a class="nb-bp-card__visual" href="/images/d.svg"><img src="/images/d.svg" alt="AWS Sec" /></a>
            </article>
          </section>
        </div>
        """
        res = self._run_node_harness(
            """
            const { doc, history, content } = createEnv(
              "https://nubenetes.com/blueprints/",
              """ + json.dumps(html) + """
            );
            content.querySelector("#nb-bp-track").value = "all";
            // Multi-select: Azure AND Security & Governance -> 1 card
            content.querySelector('.nb-bp-pill[data-bp-filter="Azure"]').click();
            content.querySelector('.nb-bp-pill[data-bp-filter="Security & Governance"]').click();
            const andVisible = content.querySelector("#nb-bp-visible").textContent;
            // Add AWS (same cloud group as Azure -> OR within group!) -> 2 cards (Azure Sec + AWS Sec)
            content.querySelector('.nb-bp-pill[data-bp-filter="AWS"]').click();
            const orAndVisible = content.querySelector("#nb-bp-visible").textContent;
            const urlTagParam = history.lastUrl;

            // Click blueprint visual to open native <dialog> lightbox
            const visual = content.querySelector(".nb-bp-card__visual");
            doc.dispatchEvent({ type: "click", button: 0, target: visual });
            const lb = doc.getElementById("nb-bp-lightbox");
            const lbOpened = Boolean(lb && lb.open && lb._shownModal);
            const lbTabsCount = lb ? lb.querySelectorAll(".nb-bp-lb-tab").length : 0;
            const lbTitle = lb ? lb.querySelector("#nb-bp-lightbox-title").textContent : "";
            return { andVisible, orAndVisible, urlTagParam, lbOpened, lbTabsCount, lbTitle };
            """
        )
        self.assertEqual(res["andVisible"], "1")
        self.assertEqual(res["orAndVisible"], "2")
        self.assertIn("tag=", res["urlTagParam"])
        self.assertTrue(res["lbOpened"])
        self.assertEqual(res["lbTabsCount"], 2)
        self.assertEqual(res["lbTitle"], "Azure Sec")

    def test_blueprint_gallery_v2_category_view_empty_and_lightbox_stepping(self):
        html = """
        <h1>Visual Architecture Blueprints Gallery</h1>
        <div class="nb-bp-gallery">
          <div class="nb-bp-gallery-controls">
            <input id="nb-bp-search" type="search" />
            <button type="button" id="nb-bp-search-clear" hidden>&times;</button>
            <select id="nb-bp-track"><option value="all" selected>All</option></select>
            <select id="nb-bp-category">
              <option value="all" selected>All Cats</option>
              <option value="azure">Azure (2)</option>
              <option value="aws">AWS (1)</option>
            </select>
            <button type="button" class="nb-bp-view-btn" data-bp-view="grid" aria-pressed="true">Grid</button>
            <button type="button" class="nb-bp-view-btn" data-bp-view="compact" aria-pressed="false">Compact</button>
            <div class="nb-bp-pill-toolbar" role="toolbar">
              <button type="button" class="nb-bp-pill active" data-bp-filter="all" data-bp-group="all" aria-pressed="true"><span class="v2-pill-label">All</span><span class="v2-pill-count">3</span></button>
              <button type="button" class="nb-bp-pill" data-bp-filter="Azure" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">Azure</span><span class="v2-pill-count">2</span></button>
              <button type="button" class="nb-bp-pill" data-bp-filter="AWS" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">AWS</span><span class="v2-pill-count">1</span></button>
            </div>
            <strong id="nb-bp-visible">3</strong>
            <button type="button" id="nb-bp-reset" hidden>Reset</button>
          </div>
          <div id="nb-bp-empty" hidden>
            <button type="button" id="nb-bp-empty-reset">Reset all</button>
          </div>
          <section class="nb-bp-track-section" data-track-section="1">
            <h2>Track 1 <span class="nb-bp-track-count">3</span></h2>
            <article class="nb-bp-card" data-track="1" data-cat="azure" data-tags="Azure" data-svgs="/images/a.svg" data-bp-title="Alpha Azure" data-deep-url="/azure/#alpha" data-search="alpha azure">
              <a class="nb-bp-card__visual" href="/images/a.svg"><img src="/images/a.svg" alt="Alpha Azure" /></a>
              <button type="button" class="nb-bp-card__cat-chip" data-bp-cat-jump="azure">Azure</button>
              <button type="button" class="nb-bp-card__tag" data-bp-tag-jump="AWS">AWS</button>
              <h3 class="nb-bp-card__title">Alpha Azure</h3>
            </article>
            <article class="nb-bp-card" data-track="1" data-cat="azure" data-tags="Azure" data-svgs="/images/b.svg" data-bp-title="Beta Azure" data-deep-url="/azure/#beta" data-search="beta azure">
              <a class="nb-bp-card__visual" href="/images/b.svg"><img src="/images/b.svg" alt="Beta Azure" /></a>
              <h3 class="nb-bp-card__title">Beta Azure</h3>
            </article>
            <article class="nb-bp-card" data-track="1" data-cat="aws" data-tags="AWS" data-svgs="/images/c.svg" data-bp-title="Gamma AWS" data-deep-url="/aws/#gamma" data-search="gamma aws">
              <a class="nb-bp-card__visual" href="/images/c.svg"><img src="/images/c.svg" alt="Gamma AWS" /></a>
              <h3 class="nb-bp-card__title">Gamma AWS</h3>
            </article>
          </section>
        </div>
        """
        res = self._run_node_harness(
            """
            const { doc, history, content } = createEnv(
              "https://nubenetes.com/blueprints/",
              """ + json.dumps(html) + """
            );
            const gallery = content.querySelector(".nb-bp-gallery");
            const catSel = content.querySelector("#nb-bp-category");
            const searchEl = content.querySelector("#nb-bp-search");
            const clearEl = content.querySelector("#nb-bp-search-clear");
            const emptyEl = content.querySelector("#nb-bp-empty");

            // Category hub filter
            catSel.value = "azure";
            catSel.dispatchEvent({ type: "change" });
            const catVisible = content.querySelector("#nb-bp-visible").textContent;
            const catUrl = history.lastUrl;

            // Clicking active category chip toggles back to all
            content.querySelector(".nb-bp-card__cat-chip").click();
            const toggledCatVisible = content.querySelector("#nb-bp-visible").textContent;

            // Card tag chip toggles AWS pill filter
            content.querySelector(".nb-bp-card__tag").click();
            const tagVisible = content.querySelector("#nb-bp-visible").textContent;

            // Reset & compact view toggle
            content.querySelector("#nb-bp-reset").click();
            content.querySelector('.nb-bp-view-btn[data-bp-view="compact"]').click();
            const isCompact = gallery.classList.contains("nb-bp-gallery--compact");
            const compactUrl = history.lastUrl;

            // Zero-results empty state + reset
            searchEl.value = "zzznomatch";
            searchEl.dispatchEvent({ type: "input" });
            const emptyShown = emptyEl.hidden === false;
            const clearShown = clearEl.hidden === false;
            content.querySelector("#nb-bp-empty-reset").click();
            const restoredVisible = content.querySelector("#nb-bp-visible").textContent;

            // Lightbox Prev / Next stepping across visible cards
            doc.dispatchEvent({ type: "click", button: 0, target: content.querySelector(".nb-bp-card__visual") });
            const lb = doc.getElementById("nb-bp-lightbox");
            const firstCounter = lb.querySelector(".nb-bp-lb-counter").textContent;
            lb.querySelector('[data-lb-action="next"]').click();
            const secondTitle = lb.querySelector("#nb-bp-lightbox-title").textContent;
            const secondCounter = lb.querySelector(".nb-bp-lb-counter").textContent;

            return {
              catVisible, catUrl, toggledCatVisible, tagVisible,
              isCompact, compactUrl, emptyShown, clearShown, restoredVisible,
              firstCounter, secondTitle, secondCounter
            };
            """
        )
        self.assertEqual(res["catVisible"], "2")
        self.assertIn("cat=azure", res["catUrl"])
        self.assertEqual(res["toggledCatVisible"], "3")
        self.assertEqual(res["tagVisible"], "1")
        self.assertTrue(res["isCompact"])
        self.assertIn("view=compact", res["compactUrl"])
        self.assertTrue(res["emptyShown"])
        self.assertTrue(res["clearShown"])
        self.assertEqual(res["restoredVisible"], "3")
        self.assertEqual(res["firstCounter"], "1 / 3")
        self.assertEqual(res["secondTitle"], "Beta Azure")
        self.assertEqual(res["secondCounter"], "2 / 3")

    def test_blueprint_right_sidebar_two_level_taxonomy_tree(self):
        html = """
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>
        <div class="nb-bp-gallery">
          <div class="nb-bp-gallery-controls">
            <input id="nb-bp-search" type="search" />
            <button type="button" id="nb-bp-search-clear" hidden>&times;</button>
            <select id="nb-bp-track">
              <option value="all" selected>All</option>
              <option value="1">Track 1</option>
              <option value="2">Track 2</option>
            </select>
            <select id="nb-bp-category">
              <option value="all" selected>All Cats</option>
              <option value="azure">Azure (2)</option>
              <option value="aws">AWS (1)</option>
            </select>
            <div class="nb-bp-pill-toolbar" role="toolbar">
              <button type="button" class="nb-bp-pill active" data-bp-filter="all" data-bp-group="all" aria-pressed="true"><span class="v2-pill-label">All</span><span class="v2-pill-count">3</span></button>
              <button type="button" class="nb-bp-pill" data-bp-filter="Azure" data-bp-group="cloud" aria-pressed="false"><span class="v2-pill-label">Azure</span><span class="v2-pill-count">2</span></button>
            </div>
            <strong id="nb-bp-visible">3</strong>
            <button type="button" id="nb-bp-reset" hidden>Reset</button>
          </div>
          <div id="nb-bp-empty" hidden><button type="button" id="nb-bp-empty-reset">Reset all</button></div>
          <div id="nb-bp-toc" class="nb-bp-toc" hidden>
            <span id="nb-bp-toc-total">3</span>
            <button type="button" id="nb-bp-toc-reset" hidden>Reset</button>
            <button type="button" id="nb-bp-toc-expand" aria-expanded="false">Expand all</button>
            <div class="nb-bp-toc__group is-open" data-toc-track-group="1">
              <button type="button" class="nb-bp-toc__toggle" data-bp-toc-toggle="1" aria-expanded="true"></button>
              <a href="#track-1" class="nb-bp-toc__track-link" data-bp-toc-track="1"><span data-toc-track-count="1">2</span></a>
              <ul class="nb-bp-toc__cats" data-toc-cats="1">
                <li><button type="button" class="nb-bp-toc__cat-btn" data-bp-toc-cat="azure" data-bp-toc-cat-track="1" aria-pressed="false"><span data-toc-cat-count="1:azure">1</span></button></li>
                <li><button type="button" class="nb-bp-toc__cat-btn" data-bp-toc-cat="aws" data-bp-toc-cat-track="1" aria-pressed="false"><span data-toc-cat-count="1:aws">1</span></button></li>
              </ul>
            </div>
            <div class="nb-bp-toc__group" data-toc-track-group="2">
              <button type="button" class="nb-bp-toc__toggle" data-bp-toc-toggle="2" aria-expanded="false"></button>
              <a href="#track-2" class="nb-bp-toc__track-link" data-bp-toc-track="2"><span data-toc-track-count="2">1</span></a>
              <ul class="nb-bp-toc__cats" data-toc-cats="2" hidden>
                <li><button type="button" class="nb-bp-toc__cat-btn" data-bp-toc-cat="azure" data-bp-toc-cat-track="2" aria-pressed="false"><span data-toc-cat-count="2:azure">1</span></button></li>
              </ul>
            </div>
            <details class="nb-bp-toc__all-hubs">
              <summary>All Hubs</summary>
              <ul>
                <li><button type="button" class="nb-bp-toc__global-cat-btn" data-bp-toc-global-cat="azure" aria-pressed="false"><span data-toc-global-cat-count="azure">2</span></button></li>
                <li><button type="button" class="nb-bp-toc__global-cat-btn" data-bp-toc-global-cat="aws" aria-pressed="false"><span data-toc-global-cat-count="aws">1</span></button></li>
              </ul>
            </details>
          </div>
          <section id="track-1" class="nb-bp-track-section" data-track-section="1" tabindex="-1">
            <article class="nb-bp-card" data-track="1" data-cat="azure" data-tags="Azure" data-search="alpha azure"><h3 class="nb-bp-card__title">Alpha Azure</h3></article>
            <article class="nb-bp-card" data-track="1" data-cat="aws" data-tags="AWS" data-search="beta aws"><h3 class="nb-bp-card__title">Beta AWS</h3></article>
          </section>
          <section id="track-2" class="nb-bp-track-section" data-track-section="2" tabindex="-1">
            <article class="nb-bp-card" data-track="2" data-cat="azure" data-tags="Azure" data-search="gamma azure"><h3 class="nb-bp-card__title">Gamma Azure</h3></article>
          </section>
        </div>
        """
        res = self._run_node_harness(
            """
            const { doc, history, content } = createEnv(
              "https://nubenetes.com/blueprints/",
              """ + json.dumps(html) + """
            );
            const sidebar = doc.querySelector(".md-sidebar--secondary");
            const secNav = sidebar.querySelector(".md-nav--secondary");
            const toc = secNav.querySelector("#nb-bp-toc");
            const mounted = Boolean(toc && !toc.hidden && sidebar.classList.contains("nb-bp-sidebar-active"));

            // Nested Track 1 -> Azure filter
            const t1AzureBtn = toc.querySelector('[data-bp-toc-cat="azure"]');
            t1AzureBtn.click();
            const nestedVis = content.querySelector("#nb-bp-visible").textContent;
            const nestedTotal = toc.querySelector("#nb-bp-toc-total").textContent;
            const nestedPressed = t1AzureBtn.getAttribute("aria-pressed");
            const nestedUrl = history.lastUrl;

            // Toggle off by clicking again
            t1AzureBtn.click();
            const toggledOffVis = content.querySelector("#nb-bp-visible").textContent;

            // Global hub filter across all tracks
            const globalAzure = toc.querySelector('[data-bp-toc-global-cat="azure"]');
            globalAzure.click();
            const globalVis = content.querySelector("#nb-bp-visible").textContent;
            const globalUrl = history.lastUrl;

            // Live search sync & zero-count marking
            const searchEl = content.querySelector("#nb-bp-search");
            searchEl.value = "alpha";
            searchEl.dispatchEvent({ type: "input" });
            const t2CntAfterSearch = toc.querySelector('[data-toc-track-count="2"]').textContent;
            const awsCatZero = toc.querySelector('[data-bp-toc-cat="aws"]').classList.contains("is-zero");

            // Global hub filter auto-opens Track 2 because it holds an Azure blueprint
            const expandBtn = toc.querySelector("#nb-bp-toc-expand");
            const autoExpandedLabel = expandBtn.textContent;
            // First click collapses all; second click expands all
            expandBtn.click();
            const t2Collapsed = !toc.querySelector('[data-toc-track-group="2"]').classList.contains("is-open");
            const collapsedLabel = expandBtn.textContent;
            expandBtn.click();
            const t2Expanded = toc.querySelector('[data-toc-track-group="2"]').classList.contains("is-open");
            const expandLabel = expandBtn.textContent;

            // Reset button in sidebar clears all filters
            toc.querySelector("#nb-bp-toc-reset").click();
            const resetVis = content.querySelector("#nb-bp-visible").textContent;
            const resetBtnHidden = toc.querySelector("#nb-bp-toc-reset").hidden;

            return {
              mounted, nestedVis, nestedTotal, nestedPressed, nestedUrl,
              toggledOffVis, globalVis, globalUrl,
              t2CntAfterSearch, awsCatZero, autoExpandedLabel, t2Collapsed, collapsedLabel, t2Expanded, expandLabel,
              resetVis, resetBtnHidden
            };
            """
        )
        self.assertTrue(res["mounted"])
        self.assertEqual(res["nestedVis"], "1")
        self.assertEqual(res["nestedTotal"], "1")
        self.assertEqual(res["nestedPressed"], "true")
        self.assertIn("track=1", res["nestedUrl"])
        self.assertIn("cat=azure", res["nestedUrl"])
        self.assertEqual(res["toggledOffVis"], "3")
        self.assertEqual(res["globalVis"], "2")
        self.assertIn("cat=azure", res["globalUrl"])
        self.assertEqual(res["t2CntAfterSearch"], "0")
        self.assertTrue(res["awsCatZero"])
        self.assertEqual(res["autoExpandedLabel"], "Collapse all")
        self.assertTrue(res["t2Collapsed"])
        self.assertEqual(res["collapsedLabel"], "Expand all")
        self.assertTrue(res["t2Expanded"])
        self.assertEqual(res["expandLabel"], "Collapse all")
        self.assertEqual(res["resetVis"], "3")
        self.assertTrue(res["resetBtnHidden"])

    def test_video_provenance_facets_playlist_hash_vidhub_and_theatre_modal(self):
        # 1. Deterministic 3-tier provenance filtering + #playlist- hash expansion
        sub_html = """
        <h1>Cloud Native Core</h1>
        <h2>AKS Courses</h2>
        <div id="playlist-PLvendor1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 🎓 Microsoft Learn · AKS for IT Admins</summary>
          <div class="video-lazy-container" data-video-id="playlist-PLvendor1" data-channel="vendor" data-format="playlist" data-duration-sec="-1"></div>
        </details>
        <div id="video-nub1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 Foundry Agents on AKS (6:46)</summary>
          <div class="video-lazy-container" data-video-id="nub1" data-channel="nubenetes" data-format="deep-dive" data-duration-sec="406"></div>
        </details>
        <div id="video-com1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 Kubernetes Documentary (30:00)</summary>
          <div class="video-lazy-container" data-video-id="com1" data-channel="community" data-format="deep-dive" data-duration-sec="1800"></div>
        </details>
        """
        res1 = self._run_node_harness(
            """
            const { content } = createEnv(
              "https://nubenetes.com/videos/cloud-native/#playlist-PLvendor1",
              """ + json.dumps(sub_html) + """
            );
            const expandedByHash = content.querySelector("details.note").open;
            const pillKeys = content.querySelectorAll(".v2-pill").map(p => p.getAttribute("data-filter"));
            content.querySelector('.v2-pill[data-filter="VENDOR"]').click();
            const vendorVisible = content.querySelectorAll("details.note").filter(d => !d.classList.contains("v2-filtered-hidden")).map(d => d.querySelector(".video-lazy-container").getAttribute("data-video-id"));
            content.querySelector(".v2-reset-btn").click();
            content.querySelector('.v2-pill[data-filter="NUBENETES"]').click();
            const nubVisible = content.querySelectorAll("details.note").filter(d => !d.classList.contains("v2-filtered-hidden")).map(d => d.querySelector(".video-lazy-container").getAttribute("data-video-id"));
            content.querySelector(".v2-reset-btn").click();
            content.querySelector('.v2-pill[data-filter="EXTERNAL"]').click();
            const comVisible = content.querySelectorAll("details.note").filter(d => !d.classList.contains("v2-filtered-hidden")).map(d => d.querySelector(".video-lazy-container").getAttribute("data-video-id"));
            return { expandedByHash, pillKeys, vendorVisible, nubVisible, comVisible };
            """
        )
        self.assertTrue(res1["expandedByHash"])
        self.assertIn("VENDOR", res1["pillKeys"])
        self.assertEqual(res1["vendorVisible"], ["playlist-PLvendor1"])
        self.assertEqual(res1["nubVisible"], ["nub1"])
        self.assertEqual(res1["comVisible"], ["com1"])

        # 2. /videos/ catalog filter bar + injected ▶ Play button + <dialog id="nb-yt-theatre"> & close cleanup
        hub_html = """
        <h1>Agentic Video Hub</h1>
        <div class="nb-vidhub-controls">
          <input type="search" id="nb-vidhub-search" />
          <span id="nb-vidhub-visible">0</span>
          <span id="nb-vidhub-total">0</span>
          <button type="button" id="nb-vidhub-reset" hidden>Reset</button>
          <button type="button" class="nb-vidhub-pill active" data-vh-filter="all" aria-pressed="true">All</button>
          <button type="button" class="nb-vidhub-pill" data-vh-filter="vendor" aria-pressed="false">Vendor</button>
          <button type="button" class="nb-vidhub-pill" data-vh-filter="blueprint" aria-pressed="false">Blueprint</button>
        </div>
        <h2>Official Cloud Vendor Video Courses and Learning Playlists</h2>
        <table>
          <tr><th>Provider</th><th>Playlist</th></tr>
          <tr><td>Microsoft Learn</td><td><a href="https://www.youtube.com/playlist?list=PLfdgU1_-HAx8">AKS for IT Admins</a> <a href="/azure/">Blueprint</a></td></tr>
        </table>
        <h2>Official Nubenetes NotebookLM Video Playlists</h2>
        <h3>AI Agents</h3>
        <table>
          <tr><th>Dimension</th><th>Playlist</th></tr>
          <tr><td>Azure SRE Agent</td><td><a href="https://www.youtube.com/playlist?list=PLRghby2v9o6Q">SRE Agent Series</a></td></tr>
        </table>
        """
        res2 = self._run_node_harness(
            """
            const { doc, content } = createEnv(
              "https://nubenetes.com/videos/",
              """ + json.dumps(hub_html) + """
            );
            const totalText = content.querySelector("#nb-vidhub-total").textContent;
            const playBtns = content.querySelectorAll(".v2-vidhub-play");
            content.querySelector('.nb-vidhub-pill[data-vh-filter="vendor"]').click();
            const vendorVisible = content.querySelector("#nb-vidhub-visible").textContent;
            content.querySelector('.nb-vidhub-pill[data-vh-filter="blueprint"]').click();
            const bpVisible = content.querySelector("#nb-vidhub-visible").textContent;
            content.querySelector('.nb-vidhub-pill[data-vh-filter="all"]').click();

            // Click ▶ Play to open native <dialog id="nb-yt-theatre">
            doc.dispatchEvent({ type: "click", button: 0, target: playBtns[0] });
            const dlg = doc.getElementById("nb-yt-theatre");
            const opened = Boolean(dlg && dlg.open && dlg._shownModal);
            const iframeSrc = dlg && dlg.querySelector("iframe") ? dlg.querySelector("iframe").getAttribute("src") : "";
            const isShortCls = dlg ? dlg.classList.contains("nb-yt-theatre--short") : true;
            dlg.close();
            const iframeAfterClose = dlg ? Boolean(dlg.querySelector("iframe")) : true;
            return { totalText, playBtnCount: playBtns.length, vendorVisible, bpVisible, opened, iframeSrc, isShortCls, iframeAfterClose };
            """
        )
        self.assertEqual(res2["totalText"], "2")
        self.assertEqual(res2["playBtnCount"], 2)
        self.assertEqual(res2["vendorVisible"], "1")
        self.assertEqual(res2["bpVisible"], "1")
        self.assertTrue(res2["opened"])
        self.assertIn("youtube-nocookie.com/embed/videoseries?list=PLfdgU1_-HAx8", res2["iframeSrc"])
        self.assertFalse(res2["isShortCls"])
        self.assertFalse(res2["iframeAfterClose"])

        # 3. Homepage Short link opens 9:16 Theatre Modal
        short_html = """
        <h1>Nubenetes Elite Portal (V2)</h1>
        <div class="video-short-card">
          <a href="https://www.youtube.com/shorts/MO4MDktKsXI" target="_blank" rel="noopener noreferrer" class="video-short-card__media">Play</a>
          <div class="video-short-card__title"><a href="https://www.youtube.com/shorts/MO4MDktKsXI">Memory Snapshots</a></div>
        </div>
        """
        res3 = self._run_node_harness(
            """
            const { doc, content } = createEnv(
              "https://nubenetes.com/",
              """ + json.dumps(short_html) + """
            );
            const link = content.querySelector(".video-short-card__media");
            doc.dispatchEvent({ type: "click", button: 0, target: link });
            const dlg = doc.getElementById("nb-yt-theatre");
            return {
              opened: Boolean(dlg && dlg.open),
              shortCls: Boolean(dlg && dlg.classList.contains("nb-yt-theatre--short")),
              src: dlg && dlg.querySelector("iframe") ? dlg.querySelector("iframe").getAttribute("src") : ""
            };
            """
        )
        self.assertTrue(res3["opened"])
        self.assertTrue(res3["shortCls"])
        self.assertIn("youtube-nocookie.com/embed/MO4MDktKsXI", res3["src"])

    def test_sovereign_eu_dora_precision_and_toolbar_a11y(self):
        cat_html = """
        <h1>DevOps Resources</h1>
        <h2>Delivery and Culture</h2>
        <ul>
          <li><a href="https://dora.dev/capabilities/generative-organizational-culture/">DORA Generative Culture</a> — Google DORA metrics and Four Keys research.</li>
          <li><a href="https://example.eu/dora-compliance">EU DORA Compliance Guide</a> — Digital Operational Resilience Act and ENS Alto controls.</li>
          <li><a href="https://example.com/graduated-program">Bootcamp Graduated Cohort</a> — Engineering team graduated from internal training.</li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { doc, content } = createEnv(
              "https://nubenetes.com/devops/",
              """ + json.dumps(cat_html) + """
            );
            const pillToolbar = content.querySelector(".v2-tag-pills");
            const roleAttr = pillToolbar ? pillToolbar.getAttribute("role") : "";
            const fgAttr = pillToolbar ? pillToolbar.getAttribute("focusgroup") : "";

            // Open More Filters drawer and toggle Sovereign EU.
            const moreBtn = content.querySelector(".v2-more-btn");
            if (moreBtn) moreBtn.click();
            const sovPill = content.querySelector('.v2-pill[data-filter="SOVEREIGN-EU"]');
            const cncfPill = content.querySelector('.v2-pill[data-filter="CNCF"]');
            let sovVisible = [];
            if (sovPill) {
              sovPill.click();
              sovVisible = content.querySelectorAll("li")
                .filter(li => !li.classList.contains("v2-filtered-hidden"))
                .map(li => li.querySelector("a").textContent);
              sovPill.click();
            }

            // Verify Escape clears search input.
            const input = content.querySelector("#v2-search-input");
            input.value = "dora";
            input.dispatchEvent({ type: "input", target: input });
            const clearBeforeEsc = content.querySelector(".v2-search-clear").hidden;
            input.dispatchEvent({ type: "keydown", key: "Escape", target: input });
            const valAfterEsc = input.value;

            // Verify roving tabindex ArrowRight on .v2-tag-pills.
            const barBtns = Array.from(pillToolbar.querySelectorAll("button"));
            barBtns[0].focus();
            pillToolbar.dispatchEvent({ type: "keydown", key: "ArrowRight", target: barBtns[0] });
            const activeAfterRight = doc.activeElement === barBtns[1];

            return {
              roleAttr,
              fgAttr,
              hasCncfPill: Boolean(cncfPill),
              sovVisible,
              clearBeforeEsc,
              valAfterEsc,
              activeAfterRight,
            };
            """
        )
        self.assertEqual(res["roleAttr"], "toolbar")
        self.assertEqual(res["fgAttr"], "toolbar wrap")
        self.assertFalse(res["hasCncfPill"])
        self.assertEqual(res["sovVisible"], ["EU DORA Compliance Guide"])
        self.assertFalse(res["clearBeforeEsc"])
        self.assertEqual(res["valAfterEsc"], "")
        self.assertTrue(res["activeAfterRight"])

    def test_topic_map_digest_tags_and_video_hub_v2_filters(self):
        # 1. /topic-map/ instant filter across heatmap tiles + directory cards
        tm_html = """
        <h1>Topic Map</h1>
        <div class="nb-tm-controls">
          <input type="search" id="nb-tm-search" />
          <button type="button" id="nb-tm-clear" hidden>&times;</button>
          <span id="nb-tm-visible">0</span>
          <span id="nb-tm-total">0</span>
          <button type="button" id="nb-tm-reset" hidden>Reset</button>
          <div class="nb-tm-pills" role="toolbar" focusgroup="toolbar wrap">
            <button type="button" class="v2-pill active" data-tm-dim="all" aria-pressed="true"><span class="v2-pill-label">All</span><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tm-dim="AI" aria-pressed="false"><span class="v2-pill-label">AI</span><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tm-dim="Cloud" aria-pressed="false"><span class="v2-pill-label">Cloud</span><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-tm-empty" hidden><button type="button" id="nb-tm-empty-reset">Reset</button></div>
        <h2>Resource Density Heatmap</h2>
        <div class="topic-heatmap">
          <div class="topic-heatmap__row" data-dim="AI"><a class="topic-heatcell" href="/ai-rag-okf/" data-dim="AI">RAG &amp; OKF</a></div>
          <div class="topic-heatmap__row" data-dim="Cloud"><a class="topic-heatcell" href="/aws-databases/" data-dim="Cloud">AWS Databases</a></div>
        </div>
        <h2>Full Category Directory</h2>
        <div class="topic-map-grid">
          <section class="topic-map-dim" data-dim="AI"><h2>AI</h2><ul><li><a href="./ai-rag-okf.md">RAG &amp; OKF</a></li></ul></section>
          <section class="topic-map-dim" data-dim="Cloud"><h2>Cloud</h2><ul><li><a href="./aws-databases.md">AWS Databases</a></li></ul></section>
        </div>
        """
        tm_res = self._run_node_harness(
            """
            const { content, history } = createEnv(
              "https://nubenetes.com/topic-map/",
              """ + json.dumps(tm_html) + """
            );
            const total = content.querySelector("#nb-tm-total").textContent;
            content.querySelector('[data-tm-dim="Cloud"]').click();
            const visCloud = content.querySelector("#nb-tm-visible").textContent;
            const aiRowHidden = content.querySelector('.topic-heatmap__row[data-dim="AI"]').classList.contains("v2-filtered-hidden");
            const aiSecHidden = content.querySelector('.topic-map-dim[data-dim="AI"]').classList.contains("v2-filtered-hidden");
            const urlDim = history.lastUrl;
            const input = content.querySelector("#nb-tm-search");
            input.value = "nomatchxyz";
            input.dispatchEvent({ type: "input", target: input });
            const emptyShown = !content.querySelector("#nb-tm-empty").hidden;
            content.querySelector("#nb-tm-empty-reset").click();
            const visAfterReset = content.querySelector("#nb-tm-visible").textContent;
            return { total, visCloud, aiRowHidden, aiSecHidden, urlDim, emptyShown, visAfterReset };
            """
        )
        self.assertEqual(tm_res["total"], "2")
        self.assertEqual(tm_res["visCloud"], "1")
        self.assertTrue(tm_res["aiRowHidden"])
        self.assertTrue(tm_res["aiSecHidden"])
        self.assertIn("dim=Cloud", tm_res["urlDim"])
        self.assertTrue(tm_res["emptyShown"])
        self.assertEqual(tm_res["visAfterReset"], "2")

        # 2. /tech-digest/ search + impact filter + empty H2 hiding
        digest_html = """
        <h1>Nubenetes Tech &amp; Cloud Intelligence Digest</h1>
        <div class="nb-digest-controls">
          <input type="search" id="nb-digest-search" />
          <button type="button" id="nb-digest-clear" hidden>&times;</button>
          <span id="nb-digest-visible">0</span>
          <span id="nb-digest-total">0</span>
          <button type="button" id="nb-digest-reset" hidden>Reset</button>
          <div class="nb-digest-pills" role="toolbar" focusgroup="toolbar wrap">
            <button type="button" class="v2-pill active" data-digest-impact="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-digest-impact="critical" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-digest-impact="high" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-digest-impact="medium" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-digest-empty" hidden><button type="button" id="nb-digest-empty-reset">Reset</button></div>
        <h2 id="h2-k8s">Kubernetes</h2>
        <table>
          <tr><th>Date</th><th>Resource</th><th>Impact</th><th>Why</th></tr>
          <tr><td>2026-12-01</td><td>Kamaji</td><td>🔴 critical</td><td>Control planes as pods</td></tr>
        </table>
        <h2 id="h2-net">Networking</h2>
        <table>
          <tr><th>Date</th><th>Resource</th><th>Impact</th><th>Why</th></tr>
          <tr><td>2026-11-01</td><td>Traefik</td><td>🟡 high</td><td>Edge routing</td></tr>
        </table>
        """
        dg_res = self._run_node_harness(
            """
            const { content, history } = createEnv(
              "https://nubenetes.com/tech-digest/",
              """ + json.dumps(digest_html) + """
            );
            const total = content.querySelector("#nb-digest-total").textContent;
            content.querySelector('[data-digest-impact="critical"]').click();
            const visCrit = content.querySelector("#nb-digest-visible").textContent;
            const netH2Hidden = content.querySelector("#h2-net").classList.contains("v2-filtered-hidden");
            const critCount = content.querySelector('[data-digest-impact="critical"] .v2-pill-count').textContent;
            return { total, visCrit, netH2Hidden, critCount, url: history.lastUrl };
            """
        )
        self.assertEqual(dg_res["total"], "2")
        self.assertEqual(dg_res["visCrit"], "1")
        self.assertTrue(dg_res["netH2Hidden"])
        self.assertEqual(dg_res["critCount"], "1")
        self.assertIn("impact=critical", dg_res["url"])

        # 3. /tags/ search + kind filter + TOC hiding + auto-open <details>
        tags_html = """
        <h1>Technical Tags Index</h1>
        <div class="nb-tags-controls">
          <input type="search" id="nb-tags-search" />
          <button type="button" id="nb-tags-clear" hidden>&times;</button>
          <span id="nb-tags-visible">0</span>
          <span id="nb-tags-total">0</span>
          <button type="button" id="nb-tags-reset" hidden>Reset</button>
          <div class="nb-tags-pills" role="toolbar" focusgroup="toolbar wrap">
            <button type="button" class="v2-pill active" data-tag-filter="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tag-filter="maturity" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tag-filter="domain" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tag-filter="language" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-tags-empty" hidden><button type="button" id="nb-tags-empty-reset">Reset</button></div>
        <h2>Label Heatmap</h2>
        <div class="v2-tag-heatmap">
          <a class="v2-heat-tag" href="#ebpf" data-tag-kind="domain" data-tag-slug="ebpf">EBPF<span class="v2-heat-n">84</span></a>
          <a class="v2-heat-tag" href="#spanish-content" data-tag-kind="language" data-tag-slug="spanish-content">Spanish<span class="v2-heat-n">20</span></a>
        </div>
        <h2 id="toc-h2">Table of Contents</h2>
        <div class="v2-tag-section" data-tag-kind="domain" data-tag-slug="ebpf" data-tag-name="ebpf"><h2>EBPF</h2><details><summary>Open</summary><ul><li>Item</li></ul></details></div>
        <div class="v2-tag-section" data-tag-kind="language" data-tag-slug="spanish-content" data-tag-name="spanish content"><h2>Spanish</h2><details><summary>Open</summary><ul><li>Item</li></ul></details></div>
        """
        tg_res = self._run_node_harness(
            """
            const { content, history } = createEnv(
              "https://nubenetes.com/tags/",
              """ + json.dumps(tags_html) + """
            );
            const input = content.querySelector("#nb-tags-search");
            input.value = "ebpf";
            input.dispatchEvent({ type: "input", target: input });
            const vis = content.querySelector("#nb-tags-visible").textContent;
            const tocHidden = content.querySelector("#toc-h2").classList.contains("v2-filtered-hidden");
            const ebpfOpen = content.querySelector('.v2-tag-section[data-tag-slug="ebpf"] details').open;
            const spHidden = content.querySelector('.v2-tag-section[data-tag-slug="spanish-content"]').classList.contains("v2-filtered-hidden");
            return { vis, tocHidden, ebpfOpen, spHidden, url: history.lastUrl };
            """
        )
        self.assertEqual(tg_res["vis"], "1")
        self.assertTrue(tg_res["tocHidden"])
        self.assertTrue(tg_res["ebpfOpen"])
        self.assertTrue(tg_res["spHidden"])
        self.assertIn("q=ebpf", tg_res["url"])

        # 4. /videos/ v2: per-pill counts + parent H2 hiding + URL persistence
        vid_v2_html = """
        <h1>Agentic Video Hub</h1>
        <div class="nb-vidhub-controls">
          <input type="search" id="nb-vidhub-search" />
          <button type="button" id="nb-vidhub-clear" hidden>&times;</button>
          <span id="nb-vidhub-visible">0</span>
          <span id="nb-vidhub-total">0</span>
          <button type="button" id="nb-vidhub-reset" hidden>Reset</button>
          <div class="nb-vidhub-pill-row" role="toolbar" focusgroup="toolbar wrap">
            <button type="button" class="nb-vidhub-pill active" data-vh-filter="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill" data-vh-filter="vendor" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill" data-vh-filter="nubenetes" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-vidhub-empty" hidden><button type="button" id="nb-vidhub-empty-reset">Reset</button></div>
        <h2 id="h2-vendor">Official Cloud Vendor Video Courses and Learning Playlists</h2>
        <div class="admonition info" id="admo-vendor">Info</div>
        <table>
          <tr><th>Provider</th><th>Playlist</th></tr>
          <tr><td>Microsoft Learn</td><td><a href="https://www.youtube.com/playlist?list=PLfdgU1_-HAx8">AKS Course</a></td></tr>
        </table>
        <h2 id="h2-nb">Official Nubenetes NotebookLM Video Playlists</h2>
        <h3>AI Agents</h3>
        <table>
          <tr><th>Dimension</th><th>Playlist</th></tr>
          <tr><td>Azure SRE</td><td><a href="https://www.youtube.com/playlist?list=PLRghby2v9o6Q">SRE Agent</a></td></tr>
        </table>
        """
        v2_res = self._run_node_harness(
            """
            const { content, history } = createEnv(
              "https://nubenetes.com/videos/",
              """ + json.dumps(vid_v2_html) + """
            );
            const vendorCnt = content.querySelector('.nb-vidhub-pill[data-vh-filter="vendor"] .v2-pill-count').textContent;
            content.querySelector('.nb-vidhub-pill[data-vh-filter="nubenetes"]').click();
            const vendorH2Hidden = content.querySelector("#h2-vendor").classList.contains("v2-filtered-hidden");
            const vendorAdmoHidden = content.querySelector("#admo-vendor").classList.contains("v2-filtered-hidden");
            const url = history.lastUrl;
            return { vendorCnt, vendorH2Hidden, vendorAdmoHidden, url };
            """
        )
        self.assertEqual(v2_res["vendorCnt"], "1")
        self.assertTrue(v2_res["vendorH2Hidden"])
        self.assertTrue(v2_res["vendorAdmoHidden"])
        self.assertIn("filter=nubenetes", v2_res["url"])

    def test_cat_intel_chips_and_theatre_modal_close_guard(self):
        cat_intel_html = """
        <h1>Jenkins and CloudBees</h1>
        <div class="v2-cat-intel">
          <div class="v2-cat-intel__stats">
            <a class="v2-intel-chip v2-intel-chip--dim" href="/topic-map/?dim=Engineering%20Pipeline">Engineering Pipeline</a>
            <a class="v2-intel-chip" href="#curated-resources" data-intel-filter="all"><strong>3</strong> Curated</a>
            <a class="v2-intel-chip v2-intel-chip--fresh" href="?f=FRESH-2025-2026#curated-resources" data-intel-filter="FRESH"><strong>1</strong> Fresh</a>
            <a class="v2-intel-chip v2-intel-chip--cncf" href="?f=CNCF#curated-resources" data-intel-filter="CNCF"><strong>1</strong> CNCF</a>
            <a class="v2-intel-chip v2-intel-chip--jump" href="#curated-resources">⚡ Filter 3 Links ↓</a>
            <a class="v2-intel-v1" href="/v1/jenkins/" target="_blank" rel="noopener">📚 V1 Archive ↗</a>
          </div>
          <div class="v2-cat-intel__media">
            <a href="https://www.youtube.com/playlist?list=PLPVp_aWNumcM">GitOps CI/CD</a>
          </div>
        </div>
        <div id="curated-resources" class="v2-resources-start"></div>
        <h2>Tools</h2>
        <ul>
          <li><strong>(2026)</strong> <a href="https://example.com/fresh-tool">Fresh Tool</a> <span class="md-tag">[DE FACTO STANDARD]</span></li>
          <li><strong>(2022)</strong> <a href="https://example.com/cncf-tool">CNCF Tool</a> <span class="md-tag">[CNCF GRADUATED]</span></li>
          <li><strong>(2021)</strong> <a href="https://example.com/old-tool">Old Tool</a> <span class="md-tag">[LEGACY]</span></li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { doc, content } = createEnv(
              "https://nubenetes.com/jenkins/",
              """ + json.dumps(cat_intel_html) + """
            );
            // 1. Clicking Fresh chip activates FRESH facet
            const freshChip = content.querySelector('[data-intel-filter="FRESH"]');
            doc.dispatchEvent({ type: "click", button: 0, target: freshChip });
            const freshVis = content.querySelectorAll("li").filter(li => !li.classList.contains("v2-filtered-hidden")).map(li => li.querySelector("a").textContent);

            // 2. Clicking CNCF chip activates CNCF facet (secondary drawer)
            const cncfChip = content.querySelector('[data-intel-filter="CNCF"]');
            doc.dispatchEvent({ type: "click", button: 0, target: cncfChip });
            const cncfVis = content.querySelectorAll("li").filter(li => !li.classList.contains("v2-filtered-hidden")).map(li => li.querySelector("a").textContent);

            // 3. Clicking Curated chip resets filters to all 3
            const allChip = content.querySelector('[data-intel-filter="all"]');
            doc.dispatchEvent({ type: "click", button: 0, target: allChip });
            const allVisCount = content.querySelectorAll("li").filter(li => !li.classList.contains("v2-filtered-hidden")).length;

            // 4. Clicking Filter jump link focuses #v2-search-input
            const jumpChip = content.querySelector(".v2-intel-chip--jump");
            doc.dispatchEvent({ type: "click", button: 0, target: jumpChip });
            const searchFocused = doc.activeElement && doc.activeElement.id === "v2-search-input";

            // 5. Companion playlist link opens #nb-yt-theatre with type="button" close (no autofocus submit race)
            const ytLink = content.querySelector(".v2-cat-intel__media a");
            doc.dispatchEvent({ type: "click", button: 0, target: ytLink });
            const dlg = doc.getElementById("nb-yt-theatre");
            const closeBtn = dlg ? dlg.querySelector(".nb-yt-theatre__close") : null;
            const closeType = closeBtn ? closeBtn.getAttribute("type") : null;
            const hasAutofocus = closeBtn ? closeBtn.getAttribute("autofocus") !== null : true;
            // Immediate synthetic bounce click (<120ms) must NOT close the dialog
            if (closeBtn) closeBtn.click();
            const stayedOpenAfterBounce = Boolean(dlg && dlg.open);
            // Explicit close() tears down the iframe cleanly
            if (dlg) dlg.close();
            const iframeAfterClose = Boolean(dlg && dlg.querySelector("iframe"));

            return { freshVis, cncfVis, allVisCount, searchFocused, closeType, hasAutofocus, stayedOpenAfterBounce, iframeAfterClose };
            """
        )
        self.assertEqual(res["freshVis"], ["Fresh Tool"])
        self.assertEqual(res["cncfVis"], ["CNCF Tool"])
        self.assertEqual(res["allVisCount"], 3)
        self.assertTrue(res["searchFocused"])
        self.assertEqual(res["closeType"], "button")
        self.assertFalse(res["hasAutofocus"])
        self.assertTrue(res["stayedOpenAfterBounce"])
        self.assertFalse(res["iframeAfterClose"])

    def test_video_dimension_chapters_cards_expand_tags_drawers_and_vidhub_cloud_domain(self):
        # 1. Learning Dimension page: chapter select, Cards/List switcher, Expand all, tag click, summary watch btn
        sub_html = """
        <h1>AI Agents and MCP</h1>
        <div id="curated-resources" class="v2-resources-start"></div>
        <h2>AI Engineering</h2>
        <div id="video-ai1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 ⭐ @nubenetes · Agent Architecture (12:00)</summary>
          <div class="video-lazy-container" data-video-id="ai1" data-video-url="https://www.youtube-nocookie.com/embed/ai1" data-watch-url="https://www.youtube.com/watch?v=ai1" data-thumb="https://i.ytimg.com/vi/ai1/mqdefault.jpg" data-channel="nubenetes" data-format="deep-dive" data-duration-sec="720" data-year="2026" data-tags="NUBENETES|DEEP-DIVE|AZURE|AI-MCP" data-hub-url="/azure/" data-hub-label="Azure Hub" data-takeaway="Agentic Azure architecture summary."></div>
          <div class="v2-video-card-footer"><div class="v2-video-card-tags"><span class="md-tag" data-vtag="AZURE">[AZURE]</span><span class="md-tag" data-vtag="AI-MCP">[AI &amp; MCP]</span></div></div>
        </details>
        <h2>Security and IAM</h2>
        <div id="video-sec1" class="v2-video-anchor"></div>
        <details class="note">
          <summary>🎬 ⭐ @nubenetes · Zero Trust MCP (8:30)</summary>
          <div class="video-lazy-container" data-video-id="sec1" data-video-url="https://www.youtube-nocookie.com/embed/sec1" data-watch-url="https://www.youtube.com/watch?v=sec1" data-thumb="https://i.ytimg.com/vi/sec1/mqdefault.jpg" data-channel="nubenetes" data-format="deep-dive" data-duration-sec="510" data-year="2026" data-tags="NUBENETES|DEEP-DIVE|SECURITY|AI-MCP" data-hub-url="/kubernetes-security/" data-hub-label="K8s Security Hub" data-takeaway="MCP Zero Trust defense in depth."></div>
          <div class="v2-video-card-footer"><div class="v2-video-card-tags"><span class="md-tag" data-vtag="SECURITY">[SECURITY &amp; IAM]</span></div></div>
        </details>
        """
        res1 = self._run_node_harness(
            """
            const { doc, history, content } = createEnv(
              "https://nubenetes.com/videos/ai-agents/",
              """ + json.dumps(sub_html) + """
            );
            const hasSubSelect = Boolean(content.querySelector(".v2-subtopic-select"));
            const hasSummaryThumb = content.querySelectorAll(".v2-vid-row-thumb").length;
            const hasSummaryWatch = content.querySelectorAll(".v2-summary-watch").length;

            // Chapter filter select narrows to 1 video
            const sel = content.querySelector(".v2-subtopic-select");
            sel.value = "security-and-iam";
            sel.dispatchEvent({ type: "change" });
            const chapVis = content.querySelectorAll("details.note").filter(d => !d.classList.contains("v2-filtered-hidden")).length;
            const chapUrl = history.lastUrl;

            // Reset & Expand all
            content.querySelector(".v2-reset-btn").click();
            const expBtn = content.querySelector(".v2-expand-toggle");
            expBtn.click();
            const allOpen = content.querySelectorAll("details.note").every(d => d.open);
            expBtn.click();
            const allClosed = content.querySelectorAll("details.note").every(d => !d.open);

            // Switch to Cards view
            content.querySelector('.v2-view-btn[data-video-view="cards"]').click();
            const cardsCount = content.querySelectorAll(".nb-vid-card").length;
            const viewUrl = history.lastUrl;
            const originHidden = content.querySelector("#video-ai1").classList.contains("v2-cards-origin-hidden");

            // Clicking #video-ai1 via Reset restores list view cleanly
            content.querySelector(".v2-reset-btn").click();
            const cardsRemoved = !content.querySelector(".v2-video-cards-wrap");

            // Click AZURE md-tag[data-vtag] badge to filter
            const azTag = content.querySelector('.md-tag[data-vtag="AZURE"]');
            doc.dispatchEvent({ type: "click", target: azTag });
            const tagVis = content.querySelectorAll("details.note").filter(d => !d.classList.contains("v2-filtered-hidden")).length;

            return { hasSubSelect, hasSummaryThumb, hasSummaryWatch, chapVis, chapUrl, allOpen, allClosed, cardsCount, viewUrl, originHidden, cardsRemoved, tagVis };
            """
        )
        self.assertTrue(res1["hasSubSelect"])
        self.assertEqual(res1["hasSummaryThumb"], 2)
        self.assertEqual(res1["hasSummaryWatch"], 2)
        self.assertEqual(res1["chapVis"], 1)
        self.assertIn("sec=security-and-iam", res1["chapUrl"])
        self.assertTrue(res1["allOpen"])
        self.assertTrue(res1["allClosed"])
        self.assertEqual(res1["cardsCount"], 2)
        self.assertIn("view=cards", res1["viewUrl"])
        self.assertTrue(res1["originHidden"])
        self.assertTrue(res1["cardsRemoved"])
        self.assertEqual(res1["tagVis"], 1)

        # 2. Ranked drawer ▶ Watch / ▶ Short injection + /videos/ Domain & Cloud filter
        hub_html = """
        <h1>Agentic Video Hub</h1>
        <div class="video-ranked-drawers">
          <details data-video-drawer="nubenetes-en-shorts">
            <summary>Top Shorts</summary>
            <ol>
              <li><a href="/videos/ai-agents/#video-abcdefghijk">Short Title</a> · <a href="https://www.youtube.com/shorts/abcdefghijk">YouTube</a></li>
            </ol>
          </details>
          <details data-video-drawer="nubenetes-en-long">
            <summary>Top Deep Dives</summary>
            <ol>
              <li><a href="/videos/cloud-native/#video-12345678901">Long Talk</a> · <a href="https://www.youtube.com/watch?v=12345678901">YouTube</a></li>
            </ol>
          </details>
        </div>
        <div class="nb-vidhub-controls">
          <input type="search" id="nb-vidhub-search" />
          <button type="button" id="nb-vidhub-clear" hidden>&times;</button>
          <select id="nb-vidhub-domain"><option value="all">All</option></select>
          <span id="nb-vidhub-visible">0</span>
          <span id="nb-vidhub-total">0</span>
          <button type="button" id="nb-vidhub-reset" hidden>Reset</button>
          <div class="nb-vidhub-pill-row" role="toolbar" focusgroup="toolbar wrap">
            <button type="button" class="nb-vidhub-pill active" data-vh-filter="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill" data-vh-filter="vendor" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill" data-vh-filter="nubenetes" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
          <div class="nb-vidhub-pill-row nb-vidhub-cloud-row" role="toolbar" focusgroup="toolbar wrap">
            <button type="button" class="nb-vidhub-pill nb-vidhub-cloud active" data-vh-cloud="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="azure" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill nb-vidhub-cloud" data-vh-cloud="aws" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-vidhub-empty" hidden><button type="button" id="nb-vidhub-empty-reset">Reset</button></div>
        <h2>Official Cloud Vendor Video Courses and Learning Playlists</h2>
        <table>
          <tr><th>Provider</th><th>Playlist</th></tr>
          <tr><td>Microsoft Azure</td><td><a href="https://www.youtube.com/playlist?list=PLfdgU1_-HAx8">AKS Course</a></td></tr>
          <tr><td>AWS Events</td><td><a href="https://www.youtube.com/playlist?list=PL2yQDdvlhXf-Gzj7psv0r9d1u9_yYAGus">AWS re:Invent EKS</a></td></tr>
        </table>
        <h2>Official Nubenetes NotebookLM Video Playlists</h2>
        <h3>AI Agents</h3>
        <table>
          <tr><th>Dimension</th><th>Playlist</th></tr>
          <tr><td>Azure SRE Agent</td><td><a href="https://www.youtube.com/playlist?list=PLRghby2v9o6Q">SRE Agent on Azure</a></td></tr>
        </table>
        """
        res2 = self._run_node_harness(
            """
            const { content, history } = createEnv(
              "https://nubenetes.com/videos/",
              """ + json.dumps(hub_html) + """
            );
            const drawerWatchBtns = content.querySelectorAll(".v2-drawer-watch");
            const shortBtnText = drawerWatchBtns[0] ? drawerWatchBtns[0].textContent : "";
            const longBtnText = drawerWatchBtns[1] ? drawerWatchBtns[1].textContent : "";

            // Azure cloud filter -> 2 (AKS Course + SRE Agent on Azure)
            content.querySelector('[data-vh-cloud="azure"]').click();
            const azureVis = content.querySelector("#nb-vidhub-visible").textContent;
            // Combine with vendor pill -> 1 (AKS Course)
            content.querySelector('[data-vh-filter="vendor"]').click();
            const azureVendorVis = content.querySelector("#nb-vidhub-visible").textContent;
            const comboUrl = history.lastUrl;

            // Reset & filter by Domain select -> AI Agents (1)
            content.querySelector("#nb-vidhub-reset").click();
            const domSel = content.querySelector("#nb-vidhub-domain");
            const domOpts = domSel.children.map(o => o.value);
            domSel.value = "ai-agents";
            domSel.dispatchEvent({ type: "change" });
            const domVis = content.querySelector("#nb-vidhub-visible").textContent;
            return { drawerWatchCount: drawerWatchBtns.length, shortBtnText, longBtnText, azureVis, azureVendorVis, comboUrl, domOpts, domVis };
            """
        )
        self.assertEqual(res2["drawerWatchCount"], 2)
        self.assertEqual(res2["shortBtnText"], "▶ Short")
        self.assertEqual(res2["longBtnText"], "▶ Watch")
        self.assertEqual(res2["azureVis"], "2")
        self.assertEqual(res2["azureVendorVis"], "1")
        self.assertIn("cloud=azure", res2["comboUrl"])
        self.assertIn("filter=vendor", res2["comboUrl"])
        self.assertIn("ai-agents", res2["domOpts"])
        self.assertEqual(res2["domVis"], "1")

    def test_universal_right_sidebar_toc_on_curation_hubs(self):
        hub_html = """
        <div class="md-sidebar md-sidebar--primary"><nav class="md-nav md-nav--primary"><ul class="md-nav__list"><li><a href="#sec-a">Mobile TOC</a></li></ul></nav></div>
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"><label class="md-nav__title">On this page</label><ul class="md-nav__list" data-md-component="toc"><li><a href="#old">Old</a></li></ul></nav></div>
        <h1>Kubernetes</h1>
        <h2 id="bp-one">Architectural Blueprint: Core Primitives</h2>
        <h3 id="bp-one-sub">Mental Model</h3>
        <h2 id="essential-picks">Essential Picks</h2>
        <div class="v2-top-picks">
          <article class="v2-pick-card"><div class="v2-pick-card__title">Pick 1</div></article>
          <article class="v2-pick-card"><div class="v2-pick-card__title">Pick 2</div></article>
        </div>
        <div id="curated-resources" class="v2-resources-start"></div>
        <h2 id="sec-alpha">Platform Engineering</h2>
        <h3 id="sub-delivery">Application Delivery (1)</h3>
        <ul>
          <li><strong>(2026)</strong> <a href="https://example.com/argo">Argo CD</a> <span class="md-tag">[DE FACTO STANDARD]</span></li>
          <li><strong>(2026)</strong> <a href="https://example.com/flux">Flux CD</a> <span class="md-tag">[CNCF GRADUATED]</span></li>
        </ul>
        <h2 id="sec-beta">Networking</h2>
        <h3 id="sub-ebpf">eBPF Data Planes</h3>
        <ul>
          <li><strong>(2025)</strong> <a href="https://example.com/cilium">Cilium</a> <span class="md-tag">[CNCF GRADUATED]</span></li>
        </ul>
        <h2 id="sec-gamma">Legacy Ops</h2>
        <ul>
          <li><strong>(2020)</strong> <a href="https://example.com/old">Legacy Tool</a> <span class="md-tag">[LEGACY]</span></li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { doc, history, content } = createEnv(
              "https://nubenetes.com/kubernetes/",
              """ + json.dumps(hub_html) + """
            );
            const secSidebar = doc.querySelector(".md-sidebar--secondary");
            const secNav = secSidebar.querySelector(".md-nav--secondary");
            const priSidebar = doc.querySelector(".md-sidebar--primary");
            const priNav = priSidebar ? priSidebar.querySelector(".md-nav__list") : null;
            const toc = secNav.querySelector("#nb-page-toc");
            const mounted = Boolean(toc && secSidebar.classList.contains("nb-bp-sidebar-active"));
            const nativeSuppressed = secNav.querySelector(".md-nav__title").classList.contains("nb-native-toc-suppressed") &&
              secNav.querySelector("ul").classList.contains("nb-native-toc-suppressed");
            const mobileUntouched = !priNav.classList.contains("nb-native-toc-suppressed");

            const zoneLabels = toc.querySelectorAll(".nb-bp-toc__zone-label").map(z => z.children[0].textContent);
            const bpLink = toc.querySelector('[data-page-toc-link="bp-one"]');
            const bpShortened = bpLink ? bpLink.textContent : "";
            const bpStartsCollapsed = !toc.querySelector('[data-page-toc-group="0-0"]').classList.contains("is-open");

            const deliveryLink = toc.querySelector('[data-page-toc-link="sub-delivery"]');
            const deliveryLabel = deliveryLink ? deliveryLink.querySelector(".nb-bp-toc__cat-label").textContent : "";
            const firstPostOpen = toc.querySelector('[data-page-toc-group="1-0"]').classList.contains("is-open");
            const initialTotal = toc.querySelector("#nb-page-toc-total").textContent;

            // Live search narrows to Cilium -> Networking count = 1, Platform Engineering = 0 (.is-zero), Reset visible, Networking auto-opens
            const searchInput = content.querySelector("#v2-search-input");
            searchInput.value = "cilium";
            searchInput.dispatchEvent({ type: "input", target: searchInput });
            const filteredTotal = toc.querySelector("#nb-page-toc-total").textContent;
            const alphaZero = toc.querySelector('[data-page-toc-link="sec-alpha"]').classList.contains("is-zero");
            const betaCount = toc.querySelector('[data-page-toc-link="sec-beta"] .nb-bp-toc__count').textContent;
            const betaAutoOpen = toc.querySelector('[data-page-toc-group="1-1"]').classList.contains("is-open");
            const resetVisible = !toc.querySelector("#nb-page-toc-reset").hidden;

            // Clicking hidden Platform Engineering link auto-resets filters and reveals Platform Engineering
            toc.querySelector('[data-page-toc-link="sec-alpha"]').click();
            const restoredAfterHiddenClick = toc.querySelector("#nb-page-toc-total").textContent;

            // Sort + Flatten, then clicking a TOC link exits flat view cleanly
            content.querySelector('.v2-seg-btn[data-sort="newest"]').click();
            content.querySelector(".v2-flat-toggle").click();
            const flatActiveBefore = Boolean(content.querySelector(".v2-flat-results-wrap"));
            toc.querySelector('[data-page-toc-link="sec-beta"]').click();
            const flatExitedAfterClick = !content.querySelector(".v2-flat-results-wrap");

            // Expand all / Collapse all toggle
            const expBtn = toc.querySelector("#nb-page-toc-expand");
            expBtn.click();
            const allExpandedText = expBtn.textContent;
            expBtn.click();
            const allCollapsedText = expBtn.textContent;

            // Reset button in sidebar resets sort/search cleanly
            toc.querySelector("#nb-page-toc-reset").click();
            const resetHiddenAfter = toc.querySelector("#nb-page-toc-reset").hidden;
            const totalAfterReset = toc.querySelector("#nb-page-toc-total").textContent;

            return {
              mounted, nativeSuppressed, mobileUntouched, zoneLabels, bpShortened, bpStartsCollapsed,
              deliveryLabel, firstPostOpen, initialTotal, filteredTotal, alphaZero, betaCount,
              betaAutoOpen, resetVisible, restoredAfterHiddenClick, flatActiveBefore, flatExitedAfterClick,
              allExpandedText, allCollapsedText, resetHiddenAfter, totalAfterReset
            };
            """
        )
        self.assertTrue(res["mounted"])
        self.assertTrue(res["nativeSuppressed"])
        self.assertTrue(res["mobileUntouched"])
        self.assertEqual(res["zoneLabels"], ["Architecture & Overview", "Curated Resources"])
        self.assertIn("📐 Core Primitives", res["bpShortened"])
        self.assertTrue(res["bpStartsCollapsed"])
        self.assertEqual(res["deliveryLabel"], "Application Delivery")
        self.assertTrue(res["firstPostOpen"])
        self.assertEqual(res["initialTotal"], "4")
        self.assertEqual(res["filteredTotal"], "1")
        self.assertTrue(res["alphaZero"])
        self.assertEqual(res["betaCount"], "1")
        self.assertTrue(res["betaAutoOpen"])
        self.assertTrue(res["resetVisible"])
        self.assertEqual(res["restoredAfterHiddenClick"], "4")
        self.assertTrue(res["flatActiveBefore"])
        self.assertTrue(res["flatExitedAfterClick"])
        self.assertEqual(res["allExpandedText"], "Collapse all")
        self.assertEqual(res["allCollapsedText"], "Expand all")
        self.assertTrue(res["resetHiddenAfter"])
        self.assertEqual(res["totalAfterReset"], "4")

    def test_universal_right_sidebar_toc_on_tags_topic_map_videos_and_digests(self):
        # 1. /tags/ 2-level grouping by data-tag-kind + click auto-opens <details>
        tags_html = """
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>
        <h1>Technical Tags Index</h1>
        <div class="nb-tags-controls">
          <input type="search" id="nb-tags-search" />
          <button type="button" id="nb-tags-clear" hidden>&times;</button>
          <span id="nb-tags-visible">0</span>
          <span id="nb-tags-total">0</span>
          <button type="button" id="nb-tags-reset" hidden>Reset</button>
          <div class="nb-tags-pills" role="toolbar">
            <button type="button" class="v2-pill active" data-tag-filter="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tag-filter="maturity" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tag-filter="domain" aria-pressed="false"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tag-filter="language" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-tags-empty" hidden><button type="button" id="nb-tags-empty-reset">Reset</button></div>
        <h2>Label Heatmap</h2>
        <div class="v2-tag-heatmap">
          <a class="v2-heat-tag" href="#de-facto" data-tag-kind="maturity" data-tag-slug="de-facto">De Facto<span class="v2-heat-n">100</span></a>
          <a class="v2-heat-tag" href="#ebpf" data-tag-kind="domain" data-tag-slug="ebpf">eBPF<span class="v2-heat-n">84</span></a>
          <a class="v2-heat-tag" href="#spanish" data-tag-kind="language" data-tag-slug="spanish">Spanish<span class="v2-heat-n">20</span></a>
        </div>
        <div class="v2-tag-section" data-tag-kind="maturity" data-tag-slug="de-facto" data-tag-name="de facto"><h2 id="de-facto">De Facto</h2><details><summary>Open</summary><ul><li>Item</li></ul></details></div>
        <div class="v2-tag-section" data-tag-kind="domain" data-tag-slug="ebpf" data-tag-name="ebpf"><h2 id="ebpf">eBPF</h2><details><summary>Open</summary><ul><li>Item</li></ul></details></div>
        <div class="v2-tag-section" data-tag-kind="language" data-tag-slug="spanish" data-tag-name="spanish"><h2 id="spanish">Spanish</h2><details><summary>Open</summary><ul><li>Item</li></ul></details></div>
        """
        r_tags = self._run_node_harness(
            """
            const { doc, content } = createEnv("https://nubenetes.com/tags/", """ + json.dumps(tags_html) + """);
            const toc = doc.querySelector("#nb-page-toc");
            const labels = toc.querySelectorAll(".nb-bp-toc__label").map(el => el.textContent);
            const initTotal = toc.querySelector("#nb-page-toc-total").textContent;
            const input = content.querySelector("#nb-tags-search");
            input.value = "ebpf";
            input.dispatchEvent({ type: "input", target: input });
            const filteredTotal = toc.querySelector("#nb-page-toc-total").textContent;
            const resetShown = !toc.querySelector("#nb-page-toc-reset").hidden;
            toc.querySelector('[data-page-toc-link="ebpf"]').click();
            const ebpfDetailsOpen = content.querySelector('.v2-tag-section[data-tag-slug="ebpf"] details').open;
            toc.querySelector("#nb-page-toc-reset").click();
            const resetTotal = toc.querySelector("#nb-page-toc-total").textContent;
            return { labels, initTotal, filteredTotal, resetShown, ebpfDetailsOpen, resetTotal };
            """
        )
        self.assertEqual(r_tags["labels"], ["Label Heatmap", "Maturity & Quality", "Technical Domains", "Languages"])
        self.assertEqual(r_tags["initTotal"], "3")
        self.assertEqual(r_tags["filteredTotal"], "1")
        self.assertTrue(r_tags["resetShown"])
        self.assertTrue(r_tags["ebpfDetailsOpen"])
        self.assertEqual(r_tags["resetTotal"], "3")

        # 2. /topic-map/ live dimension & category sync
        tm_html = """
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>
        <h1>Topic Map</h1>
        <div class="nb-tm-controls">
          <input type="search" id="nb-tm-search" />
          <button type="button" id="nb-tm-clear" hidden>&times;</button>
          <span id="nb-tm-visible">0</span><span id="nb-tm-total">0</span>
          <button type="button" id="nb-tm-reset" hidden>Reset</button>
          <div class="nb-tm-pills" role="toolbar">
            <button type="button" class="v2-pill active" data-tm-dim="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-tm-dim="AI" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-tm-empty" hidden><button type="button" id="nb-tm-empty-reset">Reset</button></div>
        <h2>Resource Density Heatmap</h2>
        <div class="topic-heatmap"><div class="topic-heatmap__row" data-dim="AI"><a class="topic-heatcell" href="/ai/">AI</a></div></div>
        <h2>Full Category Directory</h2>
        <div class="topic-map-grid">
          <section class="topic-map-dim" data-dim="AI"><h2>AI</h2><ul><li><a href="./ai.md">AI</a></li></ul></section>
          <section class="topic-map-dim" data-dim="Cloud"><h2>Cloud</h2><ul><li><a href="./aws.md">AWS</a></li><li><a href="./azure.md">Azure</a></li></ul></section>
        </div>
        """
        r_tm = self._run_node_harness(
            """
            const { doc, content } = createEnv("https://nubenetes.com/topic-map/", """ + json.dumps(tm_html) + """);
            const toc = doc.querySelector("#nb-page-toc");
            const initTotal = toc.querySelector("#nb-page-toc-total").textContent;
            content.querySelector('[data-tm-dim="AI"]').click();
            const aiTotal = toc.querySelector("#nb-page-toc-total").textContent;
            const cloudZero = toc.querySelector('[data-page-toc-link="cloud"]').classList.contains("is-zero");
            toc.querySelector("#nb-page-toc-reset").click();
            const restored = toc.querySelector("#nb-page-toc-total").textContent;
            return { initTotal, aiTotal, cloudZero, restored };
            """
        )
        self.assertEqual(r_tm["initTotal"], "3")
        self.assertEqual(r_tm["aiTotal"], "1")
        self.assertTrue(r_tm["cloudZero"])
        self.assertEqual(r_tm["restored"], "3")

        # 3. /videos/ catalog table sync
        vh_html = """
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>
        <h1>Agentic Video Hub</h1>
        <div class="nb-vidhub-controls">
          <input type="search" id="nb-vidhub-search" />
          <button type="button" id="nb-vidhub-clear" hidden>&times;</button>
          <span id="nb-vidhub-visible">0</span><span id="nb-vidhub-total">0</span>
          <button type="button" id="nb-vidhub-reset" hidden>Reset</button>
          <div class="nb-vidhub-pill-row" role="toolbar">
            <button type="button" class="nb-vidhub-pill active" data-vh-filter="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="nb-vidhub-pill" data-vh-filter="vendor" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-vidhub-empty" hidden><button type="button" id="nb-vidhub-empty-reset">Reset</button></div>
        <h2>Official Cloud Vendor Video Courses</h2>
        <table><tr><th>Provider</th><th>Playlist</th></tr><tr><td>Microsoft</td><td><a href="https://www.youtube.com/playlist?list=PL1">AKS</a></td></tr></table>
        <h2>Official Nubenetes Playlists</h2>
        <h3>AI Agents</h3>
        <table><tr><th>Dimension</th><th>Playlist</th></tr><tr><td>MCP</td><td><a href="https://www.youtube.com/playlist?list=PL2">MCP</a></td></tr></table>
        """
        r_vh = self._run_node_harness(
            """
            const { doc, content } = createEnv("https://nubenetes.com/videos/", """ + json.dumps(vh_html) + """);
            const toc = doc.querySelector("#nb-page-toc");
            const initTotal = toc.querySelector("#nb-page-toc-total").textContent;
            content.querySelector('[data-vh-filter="vendor"]').click();
            const vendorTotal = toc.querySelector("#nb-page-toc-total").textContent;
            toc.querySelector("#nb-page-toc-reset").click();
            const resetTotal = toc.querySelector("#nb-page-toc-total").textContent;
            return { initTotal, vendorTotal, resetTotal };
            """
        )
        self.assertEqual(r_vh["initTotal"], "2")
        self.assertEqual(r_vh["vendorTotal"], "1")
        self.assertEqual(r_vh["resetTotal"], "2")

        # 4. /videos/ai-agents/ chapter links sync & reset subtopic select
        vd_html = """
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>
        <h1>AI Agents and MCP</h1>
        <div id="curated-resources" class="v2-resources-start"></div>
        <h2 id="chap-ai">AI Engineering</h2>
        <div id="video-v1" class="v2-video-anchor"></div>
        <details class="note"><summary>🎬 ⭐ @nubenetes · Video One (5:00)</summary><div class="video-lazy-container" data-video-id="v1" data-channel="nubenetes" data-format="deep-dive" data-duration-sec="300"></div></details>
        <h2 id="chap-sec">Security</h2>
        <div id="video-v2" class="v2-video-anchor"></div>
        <details class="note"><summary>🎬 ⭐ @nubenetes · Video Two (6:00)</summary><div class="video-lazy-container" data-video-id="v2" data-channel="nubenetes" data-format="deep-dive" data-duration-sec="360"></div></details>
        """
        r_vd = self._run_node_harness(
            """
            const { doc, content } = createEnv("https://nubenetes.com/videos/ai-agents/", """ + json.dumps(vd_html) + """);
            const toc = doc.querySelector("#nb-page-toc");
            const heading = toc.querySelector(".nb-bp-toc__heading").textContent;
            const sel = content.querySelector(".v2-subtopic-select");
            sel.value = "security";
            sel.dispatchEvent({ type: "change" });
            const filteredTotal = toc.querySelector("#nb-page-toc-total").textContent;
            toc.querySelector('[data-page-toc-link="chap-ai"]').click();
            const restoredSelect = sel.value;
            const restoredTotal = toc.querySelector("#nb-page-toc-total").textContent;
            return { heading, filteredTotal, restoredSelect, restoredTotal };
            """
        )
        self.assertIn("Video Chapters", r_vd["heading"])
        self.assertEqual(r_vd["filteredTotal"], "1")
        self.assertEqual(r_vd["restoredSelect"], "all")
        self.assertEqual(r_vd["restoredTotal"], "2")

        # 5. /tech-digest/ live impact filter sync
        dg_html = """
        <div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>
        <h1>Intelligence Digest</h1>
        <div class="nb-digest-controls">
          <input type="search" id="nb-digest-search" />
          <button type="button" id="nb-digest-clear" hidden>&times;</button>
          <span id="nb-digest-visible">0</span><span id="nb-digest-total">0</span>
          <button type="button" id="nb-digest-reset" hidden>Reset</button>
          <div class="nb-digest-pills" role="toolbar">
            <button type="button" class="v2-pill active" data-digest-impact="all" aria-pressed="true"><span class="v2-pill-count">0</span></button>
            <button type="button" class="v2-pill" data-digest-impact="critical" aria-pressed="false"><span class="v2-pill-count">0</span></button>
          </div>
        </div>
        <div id="nb-digest-empty" hidden><button type="button" id="nb-digest-empty-reset">Reset</button></div>
        <h2>Kubernetes</h2>
        <table><tr><th>Item</th><th>Impact</th></tr><tr><td>CVE Fix</td><td>🔴 Critical</td></tr></table>
        <h2>AI</h2>
        <table><tr><th>Item</th><th>Impact</th></tr><tr><td>Minor Note</td><td>Medium</td></tr></table>
        """
        r_dg = self._run_node_harness(
            """
            const { doc, content } = createEnv("https://nubenetes.com/tech-digest/", """ + json.dumps(dg_html) + """);
            const toc = doc.querySelector("#nb-page-toc");
            const initTotal = toc.querySelector("#nb-page-toc-total").textContent;
            content.querySelector('[data-digest-impact="critical"]').click();
            const critTotal = toc.querySelector("#nb-page-toc-total").textContent;
            const aiZero = toc.querySelector('[data-page-toc-link="ai"]').classList.contains("is-zero");
            toc.querySelector("#nb-page-toc-reset").click();
            const restored = toc.querySelector("#nb-page-toc-total").textContent;
            return { initTotal, critTotal, aiZero, restored };
            """
        )
        self.assertEqual(r_dg["initTotal"], "2")
        self.assertEqual(r_dg["critTotal"], "1")
        self.assertTrue(r_dg["aiZero"])
        self.assertEqual(r_dg["restored"], "2")

    def test_toc_empty_collapse_section_jump_filter_and_mobile_drawer(self):
        sections_html = []
        for i in range(1, 13):
            extra_h3 = ""
            if i == 1:
                extra_h3 = "".join(
                    f'<h3 id="sub-1-{j}">Subitem {j}</h3><ul><li><strong>(2026)</strong> <a href="https://example.com/s1-{j}">Tool 1-{j}</a></li></ul>'
                    for j in range(1, 8)
                )
            needle = "TargetNeedle" if i == 4 else f"Item{i}"
            sections_html.append(
                f'<h2 id="sec-{i}">Chapter {i}</h2>{extra_h3}'
                f'<ul><li><strong>(2026)</strong> <a href="https://example.com/{i}">{needle}</a></li></ul>'
            )
        page_html = (
            '<div class="md-sidebar md-sidebar--secondary"><nav class="md-nav md-nav--secondary"></nav></div>'
            '<h1>Mega Hub</h1>'
            '<div id="curated-resources" class="v2-resources-start"></div>'
            + "".join(sections_html)
        )
        res = self._run_node_harness(
            """
            const { doc, content } = createEnv(
              "https://nubenetes.com/mega-hub/",
              """ + json.dumps(page_html) + """
            );
            const secSidebar = doc.querySelector(".md-sidebar--secondary");
            const secNav = secSidebar.querySelector(".md-nav--secondary");
            const toc = doc.querySelector("#nb-page-toc");

            // 1. Mini-filter exists because total TOC entries >= 18 (12 H2 + 7 H3 = 19)
            const jumpInput = toc.querySelector("#nb-page-toc-filter-input");
            const hasJumpFilter = Boolean(jumpInput);

            // Jump filter hides non-matching TOC rows without hiding main page li items
            jumpInput.value = "subitem 5";
            jumpInput.dispatchEvent({ type: "input", target: jumpInput });
            const sec2HiddenInToc = toc.querySelector('[data-page-toc-group="0-1"]').classList.contains("is-toc-search-hidden");
            const sub5ParentOpen = toc.querySelector('[data-page-toc-group="0-0"]').classList.contains("is-open");
            const pageLisStillVisible = content.querySelectorAll("li").filter(li => li.classList.contains("v2-filtered-hidden")).length === 0;

            // Escape clears mini-filter
            jumpInput.dispatchEvent({ type: "keydown", key: "Escape", preventDefault() {} });
            const sec2Restored = !toc.querySelector('[data-page-toc-group="0-1"]').classList.contains("is-toc-search-hidden");

            // 2. Main search filter collapses empty >10 groups and shows +N empty toggle
            const mainSearch = content.querySelector("#v2-search-input");
            mainSearch.value = "targetneedle";
            mainSearch.dispatchEvent({ type: "input", target: mainSearch });
            const emptyToggle = toc.querySelector("#nb-page-toc-empty-toggle");
            const emptyToggleShown = !emptyToggle.hidden;
            const emptyToggleText = emptyToggle.textContent;
            const sec1Collapsed = toc.querySelector('[data-page-toc-group="0-0"]').classList.contains("is-filter-collapsed");
            const sec4Visible = !toc.querySelector('[data-page-toc-group="0-3"]').classList.contains("is-filter-collapsed");
            const mobCountFiltered = doc.querySelector("#nb-mob-toc-count").textContent;

            // Toggle empty sections open
            emptyToggle.click();
            const sec1ShownAfterToggle = !toc.querySelector('[data-page-toc-group="0-0"]').classList.contains("is-filter-collapsed");

            // Reset restores everything
            toc.querySelector("#nb-page-toc-reset").click();
            const emptyToggleHiddenAfterReset = emptyToggle.hidden;
            const mobCountReset = doc.querySelector("#nb-mob-toc-count").textContent;

            // 3. Mobile drawer moves #nb-page-toc into dialog and returns it on link click
            const mobBtn = doc.querySelector("#nb-mob-toc-btn");
            const mobDlg = doc.querySelector("#nb-mob-toc-dialog");
            mobBtn.click();
            const dlgOpened = Boolean(mobDlg.open);
            const tocMovedIntoSheet = Boolean(mobDlg.querySelector(".nb-mob-toc-sheet__body").querySelector("#nb-page-toc"));
            mobDlg.querySelector('[data-page-toc-link="sec-4"]').click();
            const dlgClosedAfterNav = !mobDlg.open;
            const tocReturnedHome = Boolean(secNav.querySelector("#nb-page-toc"));

            return {
              hasJumpFilter, sec2HiddenInToc, sub5ParentOpen, pageLisStillVisible, sec2Restored,
              emptyToggleShown, emptyToggleText, sec1Collapsed, sec4Visible, mobCountFiltered,
              sec1ShownAfterToggle, emptyToggleHiddenAfterReset, mobCountReset,
              dlgOpened, tocMovedIntoSheet, dlgClosedAfterNav, tocReturnedHome
            };
            """
        )
        self.assertTrue(res["hasJumpFilter"])
        self.assertTrue(res["sec2HiddenInToc"])
        self.assertTrue(res["sub5ParentOpen"])
        self.assertTrue(res["pageLisStillVisible"])
        self.assertTrue(res["sec2Restored"])
        self.assertTrue(res["emptyToggleShown"])
        self.assertIn("empty sections hidden", res["emptyToggleText"])
        self.assertTrue(res["sec1Collapsed"])
        self.assertTrue(res["sec4Visible"])
        self.assertEqual(res["mobCountFiltered"], "1")
        self.assertTrue(res["sec1ShownAfterToggle"])
        self.assertTrue(res["emptyToggleHiddenAfterReset"])
        self.assertEqual(res["mobCountReset"], "19")
        self.assertTrue(res["dlgOpened"])
        self.assertTrue(res["tocMovedIntoSheet"])
        self.assertTrue(res["dlgClosedAfterNav"])
        self.assertTrue(res["tocReturnedHome"])

    def test_css_and_js_compatibility_guards(self):
        css = ELITE_CSS.read_text(encoding="utf-8")
        for token in (
            ".v2-sort-select",
            ".video-shorts-grid",
            ".v2-segmented",
            ".v2-seg-btn[aria-pressed=\"true\"]",
            ".v2-more-pills",
            ".v2-flat-toggle",
            ".v2-cat-intel",
            ".v2-top-picks",
            "dialog.nb-bp-lightbox:modal",
            "dialog.nb-yt-theatre:modal",
            ".v2-inline-watch",
            ".nb-vidhub-controls",
            ".nb-vid-dim-grid",
            ".nb-viddim-intel",
            ".v2-vid-row-thumb",
            ".nb-vid-card-grid",
            ".nb-tm-controls",
            ".nb-digest-controls",
            ".nb-tags-controls",
            ".nb-hub-empty",
            ".nb-bp-toc__cat-link",
            ".nb-bp-toc__zone-label",
            ".nb-native-toc-suppressed",
            ".nb-bp-toc__filter-input",
            ".nb-bp-toc__empty-toggle",
            ".nb-mob-toc-btn",
            "dialog.nb-mob-toc-dialog:modal",
            ".video-lazy-playlist-bg",
            "overscroll-behavior: contain",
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
            "ensureBlueprintLightbox",
            "ensureVideoTheatreModal",
            "initVideoHubCatalogFilter",
            "initRankedDrawerWatchButtons",
            "initTopicMapFilter",
            "initDigestFilter",
            "initTagsIndexFilter",
            "initUniversalRightSidebarToc",
            "initMobileTocDrawer",
            "nb-page-toc",
            ".v2-resources-start",
            "focusgroup=\"toolbar wrap\"",
            "initPrimaryNavSidebar",
            "openGlobalPortalSearch",
            "mountShareViewControl",
            "nb_v2_cat_counts_v1",
        ):
            self.assertIn(token, js)
        for css_tok in (
            ".nb-pri-nav-tools",
            ".nb-pri-nav-count",
            ".nb-search-rescue",
            ".v2-share-btn",
            ".v2-share-tip",
            "content-visibility: auto",
            "contain-intrinsic-size: auto none auto",
        ):
            self.assertIn(css_tok, css)

    def test_primary_nav_sidebar_filter_collapse_and_counts(self):
        nav_html = """
        <div class="md-sidebar md-sidebar--primary">
          <nav class="md-nav md-nav--primary">
            <ul class="md-nav__list">
              <li class="md-nav__item"><a class="md-nav__link" href="/blueprints/">Blueprints</a></li>
              <li class="md-nav__item md-nav__item--nested">
                <input class="md-nav__toggle md-toggle" type="checkbox" id="__nav_1" />
                <label class="md-nav__link" for="__nav_1">AI</label>
                <nav class="md-nav" aria-expanded="false">
                  <ul class="md-nav__list">
                    <li class="md-nav__item"><a class="md-nav__link" href="/ai-agents-mcp/">AI Agents &amp; MCP</a></li>
                    <li class="md-nav__item"><a class="md-nav__link" href="/mlops/">MLOps</a></li>
                  </ul>
                </nav>
              </li>
              <li class="md-nav__item md-nav__item--nested">
                <input class="md-nav__toggle md-toggle" type="checkbox" id="__nav_2" />
                <label class="md-nav__link" for="__nav_2">Cloud</label>
                <nav class="md-nav" aria-expanded="false">
                  <ul class="md-nav__list">
                    <li class="md-nav__item"><a class="md-nav__link" href="/kubernetes/">Kubernetes</a></li>
                  </ul>
                </nav>
              </li>
            </ul>
          </nav>
        </div>
        <h1>Home</h1>
        """
        api_index = {
            "categories": [
                {"slug": "ai-agents-mcp", "resource_count": 142},
                {"slug": "mlops", "resource_count": 88},
                {"slug": "kubernetes", "resource_count": 668},
            ]
        }
        res = self._run_node_harness(
            """
            return (async () => {
              const { doc, fetchCalls, sessionStorage } = createEnv(
                "https://nubenetes.com/",
                """ + json.dumps(nav_html) + """,
                { apiIndex: """ + json.dumps(api_index) + """ }
              );
              await new Promise(r => setImmediate(r));
              await new Promise(r => setImmediate(r));
              const tools = doc.getElementById("nb-pri-nav-tools");
              const input = doc.getElementById("nb-pri-nav-filter");
              const btn = doc.getElementById("nb-pri-nav-collapse");
              const t1 = doc.getElementById("__nav_1");
              const t2 = doc.getElementById("__nav_2");
              const k8sLink = doc.querySelector("a[href='/kubernetes/']");
              const k8sBadge = k8sLink ? k8sLink.querySelector(".nb-pri-nav-count") : null;
              const initLabel = btn.textContent;

              // Filter expands matching nested group and hides unrelated groups
              input.value = "kube";
              input.dispatchEvent({ type: "input" });
              const t1AfterFilter = Boolean(t1.checked);
              const t2AfterFilter = Boolean(t2.checked);
              const t1Hidden = t1.parentElement.classList.contains("is-pri-nav-hidden");
              const t2Hidden = t2.parentElement.classList.contains("is-pri-nav-hidden");

              // Escape clears and restores original collapsed states
              input.dispatchEvent({ type: "keydown", key: "Escape" });
              const t2Restored = Boolean(t2.checked);
              const emptyAfterClear = doc.getElementById("nb-pri-nav-empty").hidden;

              // Expand all -> Collapse all
              btn.click();
              const expandedBoth = Boolean(t1.checked && t2.checked);
              const expandedLabel = btn.textContent;
              btn.click();
              const collapsedBoth = Boolean(!t1.checked && !t2.checked);

              // Nonsense query shows empty note
              input.value = "zzznomatch";
              input.dispatchEvent({ type: "input" });
              const emptyVisible = !doc.getElementById("nb-pri-nav-empty").hidden;

              return {
                mounted: Boolean(tools),
                fetchCount: fetchCalls.length,
                cached: Boolean(sessionStorage.getItem("nb_v2_cat_counts_v1")),
                k8sBadge: k8sBadge ? k8sBadge.textContent : "",
                initLabel, t1AfterFilter, t2AfterFilter, t1Hidden, t2Hidden,
                t2Restored, emptyAfterClear, expandedBoth, expandedLabel,
                collapsedBoth, emptyVisible
              };
            })();
            """
        )
        self.assertTrue(res["mounted"])
        self.assertEqual(res["fetchCount"], 1)
        self.assertTrue(res["cached"])
        self.assertEqual(res["k8sBadge"], "668")
        self.assertEqual(res["initLabel"], "Expand all")
        self.assertFalse(res["t1AfterFilter"])
        self.assertTrue(res["t2AfterFilter"])
        self.assertTrue(res["t1Hidden"])
        self.assertFalse(res["t2Hidden"])
        self.assertFalse(res["t2Restored"])
        self.assertTrue(res["emptyAfterClear"])
        self.assertTrue(res["expandedBoth"])
        self.assertEqual(res["expandedLabel"], "Collapse all")
        self.assertTrue(res["collapsedBoth"])
        self.assertTrue(res["emptyVisible"])

    def test_cross_portal_search_rescue_and_share_view_button(self):
        hub_html = """
        <input type="checkbox" id="__search" />
        <input type="text" class="md-search__input" />
        <h1>Kubernetes</h1>
        <h2>Core</h2>
        <ul>
          <li><a href="https://kubernetes.io/docs/">Kubernetes Docs</a> [ENTERPRISE-STABLE]</li>
          <li><a href="https://helm.sh/">Helm Charts</a> [COMMUNITY-TOOL]</li>
        </ul>
        """
        res = self._run_node_harness(
            """
            return (async () => {
              const { doc, history, copied } = createEnv(
                "https://nubenetes.com/kubernetes/",
                """ + json.dumps(hub_html) + """,
                { deferTimers: true }
              );
              const searchInput = doc.querySelector(".v2-search-input");
              const shareWrap = doc.querySelector(".v2-share-wrap");
              const shareBtn = doc.querySelector(".v2-share-btn");
              const shareTip = doc.querySelector(".v2-share-tip");
              const initiallyHidden = Boolean(shareWrap.hidden);
              const rescueHiddenInit = !doc.querySelector(".nb-search-rescue");

              // Query with 0 matches reveals both Share view and Search Rescue bar
              searchInput.value = "envoy-gateway";
              searchInput.dispatchEvent({ type: "input" });
              const rescue = doc.querySelector(".nb-search-rescue");
              const rescueShown = Boolean(rescue && !rescue.hidden);
              const shareShown = !shareWrap.hidden;
              const links = rescue.querySelectorAll("a").map(a => a.getAttribute("href"));

              // Clicking "Search all 194 Hubs" opens Material global search pre-filled
              const globalBtn = rescue.querySelector("[data-nb-rescue-global]");
              globalBtn.click();
              const searchChecked = Boolean(doc.getElementById("__search").checked);
              const globalVal = doc.querySelector(".md-search__input").value;

              // Share view copies exact URL & populates external role="status" bubble
              shareBtn.click();
              await new Promise(r => setImmediate(r));
              const copiedUrl = copied[0] || "";
              const tipRole = shareTip.getAttribute("role");
              const tipText = shareTip.textContent;
              const hasCopiedAttr = shareBtn.getAttribute("data-copied") !== null;

              return {
                initiallyHidden, rescueHiddenInit, rescueShown, shareShown,
                links, searchChecked, globalVal, copiedUrl, tipRole, tipText,
                hasCopiedAttr, historyUrl: history.lastUrl
              };
            })();
            """
        )
        self.assertTrue(res["initiallyHidden"])
        self.assertTrue(res["rescueHiddenInit"])
        self.assertTrue(res["rescueShown"])
        self.assertTrue(res["shareShown"])
        self.assertIn("/topic-map/?q=envoy-gateway", res["links"])
        self.assertIn("/blueprints/?q=envoy-gateway", res["links"])
        self.assertIn("/videos/?q=envoy-gateway", res["links"])
        self.assertTrue(res["searchChecked"])
        self.assertEqual(res["globalVal"], "envoy-gateway")
        self.assertIn("q=envoy-gateway", res["copiedUrl"])
        self.assertEqual(res["tipRole"], "status")
        self.assertEqual(res["tipText"].strip(), "Link copied")
        self.assertTrue(res["hasCopiedAttr"])

    def test_wave4_omnisearch_cmd_k_hero_and_query_url(self):
        home_html = """
        <input type="checkbox" id="__search" />
        <input type="text" class="md-search__input" />
        <div class="nb-hero-omnisearch">
          <button type="button" id="nb-hero-search-trigger">Search</button>
          <button type="button" data-hero-q="eBPF">eBPF</button>
        </div>
        <h1>Nubenetes</h1>
        """
        res = self._run_node_harness(
            """
            const { doc } = createEnv(
              "https://nubenetes.com/?q=cilium",
              """ + json.dumps(home_html) + """
            );
            const toggle = doc.getElementById("__search");
            const gInput = doc.querySelector(".md-search__input");
            const autoOpened = Boolean(toggle.checked);
            const autoQuery = gInput.value;

            // Cmd+K toggles closed when open, then open again when closed
            doc.dispatchEvent({ type: "keydown", key: "k", metaKey: true, ctrlKey: false, altKey: false, shiftKey: false });
            const closedOnCmdK = !toggle.checked;
            doc.dispatchEvent({ type: "keydown", key: "k", metaKey: false, ctrlKey: true, altKey: false, shiftKey: false });
            const openedOnCtrlK = Boolean(toggle.checked);

            // Slash fallback opens global search when page has no local filter
            toggle.checked = false;
            doc.activeElement = null;
            doc.dispatchEvent({ type: "keydown", key: "/", metaKey: false, ctrlKey: false, altKey: false });
            const openedOnSlash = Boolean(toggle.checked);

            // Quick jump chip pre-fills global search
            const chip = doc.querySelector("[data-hero-q='eBPF']");
            chip.click();
            const chipVal = gInput.value;

            return { autoOpened, autoQuery, closedOnCmdK, openedOnCtrlK, openedOnSlash, chipVal };
            """
        )
        self.assertTrue(res["autoOpened"])
        self.assertEqual(res["autoQuery"], "cilium")
        self.assertTrue(res["closedOnCmdK"])
        self.assertTrue(res["openedOnCtrlK"])
        self.assertTrue(res["openedOnSlash"])
        self.assertEqual(res["chipVal"], "eBPF")

    def test_wave4_awesome_grid_sync_v1_bridge_and_responsive_tables(self):
        page_html = """
        <div class="md-sidebar md-sidebar--primary">
          <nav class="md-nav md-nav--primary">
            <ul class="md-nav__list">
              <li><a class="md-nav__link" href="https://nubenetes.com/v1/">Back to V1</a></li>
            </ul>
          </nav>
        </div>
        <a class="nb-quicknav__menu-muted" href="/v1/">V1 Archive</a>
        <h1>Awesome Lists</h1>
        <div class="v2-cat-intel"><a class="v2-intel-v1" href="/v1/other-awesome-lists/">V1</a></div>
        <div class="awesome-grid">
          <a class="awesome-card" href="#cloud-native">
            <span class="awesome-card__name">Cloud Native</span>
            <span class="awesome-card__count">2</span>
          </a>
          <a class="awesome-card" href="#security">
            <span class="awesome-card__name">Security</span>
            <span class="awesome-card__count">1</span>
          </a>
        </div>
        <div id="curated-resources" class="v2-resources-start"></div>
        <h2 id="cloud-native">Cloud Native</h2>
        <ul>
          <li><a href="https://github.com/a/k8s">Awesome Kubernetes</a> [DE FACTO STANDARD]</li>
          <li><a href="https://github.com/b/helm">Awesome Helm</a> [COMMUNITY-TOOL]</li>
        </ul>
        <h2 id="security">Security</h2>
        <ul>
          <li><a href="https://github.com/c/sec">Awesome AppSec</a> [COMMUNITY-TOOL]</li>
        </ul>
        <div class="md-typeset__scrollwrap">
          <table><thead><tr><th>Col 1</th><th>Col 2</th></tr></thead><tbody><tr><td>A</td><td>B</td></tr></tbody></table>
        </div>
        """
        res = self._run_node_harness(
            """
            const { doc } = createEnv(
              "https://nubenetes.com/other-awesome-lists/",
              """ + json.dumps(page_html) + """
            );
            const priV1 = doc.querySelector(".md-sidebar--primary").querySelector("a").getAttribute("href");
            const qnV1 = doc.querySelector(".nb-quicknav__menu-muted").getAttribute("href");

            const searchInput = doc.querySelector(".v2-search-input");
            searchInput.value = "helm";
            searchInput.dispatchEvent({ type: "input" });

            const cnCard = doc.querySelector("a[href='#cloud-native']");
            const secCard = doc.querySelector("a[href='#security']");
            const cnCount = cnCard.querySelector(".awesome-card__count").textContent;
            const secZero = secCard.classList.contains("is-zero");
            const secHidden = secCard.classList.contains("v2-filtered-hidden");

            searchInput.value = "";
            searchInput.dispatchEvent({ type: "input" });
            const cnRestored = cnCard.querySelector(".awesome-card__count").textContent;
            const secRestored = !secCard.classList.contains("is-zero") && !secCard.classList.contains("v2-filtered-hidden");

            // Simulate overflowing table wrapper
            const wrap = doc.querySelector(".md-typeset__scrollwrap");
            wrap.scrollWidth = 900;
            wrap.clientWidth = 400;
            wrap.scrollLeft = 0;
            // Re-run via scroll listener trigger after mocking dimensions
            wrap.dispatchEvent({ type: "scroll" });
            const tabIdx = wrap.getAttribute("tabindex");
            const roleAttr = wrap.getAttribute("role");
            const rightAtStart = wrap.classList.contains("nb-table-more-right");
            const leftAtStart = wrap.classList.contains("nb-table-more-left");
            wrap.scrollLeft = 100;
            wrap.dispatchEvent({ type: "scroll" });
            const bothMid = wrap.classList.contains("nb-table-more-left") && wrap.classList.contains("nb-table-more-right");

            return { priV1, qnV1, cnCount, secZero, secHidden, cnRestored, secRestored, tabIdx, roleAttr, rightAtStart, leftAtStart, bothMid };
            """
        )
        self.assertEqual(res["priV1"], "/v1/other-awesome-lists/")
        self.assertEqual(res["qnV1"], "/v1/other-awesome-lists/")
        self.assertEqual(res["cnCount"], "1")
        self.assertTrue(res["secZero"])
        self.assertTrue(res["secHidden"])
        self.assertEqual(res["cnRestored"], "2")
        self.assertTrue(res["secRestored"])
        self.assertEqual(res["tabIdx"], "0")
        self.assertEqual(res["roleAttr"], "region")
        self.assertTrue(res["rightAtStart"])
        self.assertFalse(res["leftAtStart"])
        self.assertTrue(res["bothMid"])

    def test_v1_extra_js_skips_youtube_without_player_and_bridges_to_v2(self):
        extra_js = ROOT / "docs" / "javascript" / "extra.js"
        chk = subprocess.run(["node", "--check", str(extra_js)], capture_output=True, text=True)
        self.assertEqual(chk.returncode, 0, chk.stderr)

        script = r"""
const fs = require("fs");
const vm = require("vm");
function runV1(pathname) {
  const appended = [];
  const attrs = {};
  const bridgeContainer = { children: [], insertBefore(n) { this.children.push(n); }, appendChild(n) { this.children.push(n); } };
  const h1 = { nextSibling: null, parentNode: bridgeContainer };
  const v2NavLink = {
    attrs: { href: "https://nubenetes.com/" },
    getAttribute(k) { return this.attrs[k] || null; },
    setAttribute(k, v) { this.attrs[k] = String(v); }
  };
  let domCb = null;
  const doc = {
    getElementById() { return null; },
    getElementsByTagName() { return [{ parentNode: { insertBefore(el) { appended.push(el.src); } } }]; },
    querySelector(sel) {
      if (sel === ".md-content__inner") return { querySelector(s) { return s === "h1" ? h1 : null; } };
      return null;
    },
    querySelectorAll() { return [v2NavLink]; },
    createElement(tag) {
      return {
        tagName: tag.toUpperCase(),
        attrs: {},
        children: [],
        setAttribute(k, v) { this.attrs[k] = String(v); },
        getAttribute(k) { return this.attrs[k] || null; },
        appendChild(c) { this.children.push(c); }
      };
    },
    createTextNode(t) { return { text: String(t) }; },
    addEventListener(type, fn) { if (type === "DOMContentLoaded") domCb = fn; },
    head: { appendChild(el) { appended.push(el.src); } }
  };
  const win = { location: { pathname } };
  vm.createContext({ window: win, document: doc, setTimeout, clearTimeout });
  vm.runInContext(fs.readFileSync(""" + json.dumps(str(extra_js)) + r""", "utf8"), vm.createContext({ window: win, document: doc, setTimeout, clearTimeout }));
  if (domCb) domCb();
  const bar = bridgeContainer.children[0] || null;
  const btn = bar ? bar.children[1] : null;
  return { ytLoaded: appended.length > 0, navHref: v2NavLink.getAttribute("href"), bridgeHref: btn ? btn.getAttribute("href") : null };
}
console.log(JSON.stringify({ k8s: runV1("/v1/kubernetes/"), chef: runV1("/v1/chef/"), home: runV1("/v1/") }));
"""
        proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"{proc.stdout}\n{proc.stderr}")
        out = json.loads(proc.stdout.strip())
        self.assertFalse(out["k8s"]["ytLoaded"])
        self.assertEqual(out["k8s"]["navHref"], "https://nubenetes.com/kubernetes/")
        self.assertEqual(out["k8s"]["bridgeHref"], "https://nubenetes.com/kubernetes/")
        self.assertEqual(out["chef"]["bridgeHref"], "https://nubenetes.com/ansible/")
        self.assertEqual(out["home"]["navHref"], "https://nubenetes.com/")
        self.assertIsNone(out["home"]["bridgeHref"])

    def test_wave5_left_sidebar_bp_toc_twin_persistence_and_quicknav_active(self):
        nav_and_qn_html = """
        <nav class="nb-quicknav">
          <span class="nb-quicknav__group">
            <button class="nb-quicknav__btn" popovertarget="nb-pop-guide" type="button">Portal Guide</button>
            <div class="nb-quicknav__menu" id="nb-pop-guide">
              <a href="/blueprints/">Blueprints</a>
              <a href="/about/">About</a>
            </div>
          </span>
          <span class="nb-quicknav__group">
            <button class="nb-quicknav__btn" popovertarget="nb-pop-blueprints" type="button">Blueprints</button>
            <div class="nb-quicknav__menu" id="nb-pop-blueprints">
              <a href="/blueprints/">All Blueprints</a>
            </div>
          </span>
          <span class="nb-quicknav__group">
            <button class="nb-quicknav__btn" popovertarget="nb-pop-k8s" type="button">Kubernetes</button>
            <div class="nb-quicknav__menu" id="nb-pop-k8s">
              <a href="/kubernetes/">Overview</a>
              <span class="nb-quicknav__subwrap">
                <button class="nb-quicknav__subtrigger" popovertarget="nb-pop-ocp" type="button">OpenShift</button>
                <div class="nb-quicknav__menu" id="nb-pop-ocp">
                  <a href="/ocp5/">OpenShift 5</a>
                </div>
              </span>
            </div>
          </span>
        </nav>
        <div class="md-sidebar md-sidebar--primary">
          <nav class="md-nav md-nav--primary">
            <ul class="md-nav__list">
              <li class="md-nav__item"><a class="md-nav__link" href="https://nubenetes.com/v1/">Back to V1</a></li>
              <li class="md-nav__item"><a class="md-nav__link" href="/blueprints/">Blueprints</a></li>
              <li class="md-nav__item md-nav__item--nested">
                <input class="md-nav__toggle md-toggle" type="checkbox" id="__nav_pg" />
                <label class="md-nav__link" for="__nav_pg">Portal Guide</label>
                <nav class="md-nav" aria-expanded="false">
                  <ul class="md-nav__list">
                    <li class="md-nav__item"><a class="md-nav__link" href="/topic-map/">Topic Map</a></li>
                  </ul>
                </nav>
              </li>
              <li class="md-nav__item md-nav__item--nested">
                <input class="md-nav__toggle md-toggle" type="checkbox" id="__nav_ai" />
                <label class="md-nav__link" for="__nav_ai">AI</label>
                <nav class="md-nav" aria-expanded="false">
                  <ul class="md-nav__list">
                    <li class="md-nav__item"><a class="md-nav__link" href="/ai-agents-mcp/">AI Agents &amp; MCP</a></li>
                    <li class="md-nav__item"><a class="md-nav__link" href="/mlops/">MLOps</a></li>
                  </ul>
                </nav>
              </li>
              <li class="md-nav__item md-nav__item--nested">
                <input class="md-nav__toggle md-toggle" type="checkbox" id="__nav_cloud" />
                <label class="md-nav__link" for="__nav_cloud">Cloud</label>
                <nav class="md-nav" aria-expanded="false">
                  <ul class="md-nav__list">
                    <li class="md-nav__item"><a class="md-nav__link" href="/ocp5/">OpenShift 5</a></li>
                    <li class="md-nav__item"><a class="md-nav__link" href="/kubernetes/">Kubernetes</a></li>
                  </ul>
                </nav>
              </li>
            </ul>
          </nav>
        </div>
        <h1>OpenShift 5</h1>
        """
        res = self._run_node_harness(
            """
            const { doc, sessionStorage } = createEnv(
              "https://nubenetes.com/ocp5/",
              """ + json.dumps(nav_and_qn_html) + """
            );
            const priSidebar = doc.querySelector(".md-sidebar--primary");
            const priToc = doc.getElementById("nb-pri-toc");
            const hasTwinClass = Boolean(priToc && priToc.classList.contains("nb-bp-toc") && priSidebar.classList.contains("nb-pri-sidebar-active"));
            const zoneTexts = priToc.querySelectorAll(".nb-bp-toc__zone-label").map(z => z.children[0].textContent);
            const totalText = doc.getElementById("nb-pri-toc-total").textContent;
            const ocpLink = priToc.querySelector("a[href='/ocp5/']");
            const ocpActive = Boolean(ocpLink && ocpLink.classList.contains("is-active"));

            // Filter updates parent dimension badge count and total
            const fInput = doc.getElementById("nb-pri-nav-filter");
            fInput.value = "mlops";
            fInput.dispatchEvent({ type: "input" });
            const aiGrp = priToc.querySelector("[data-pri-group='AI']");
            const aiCountFiltered = aiGrp.querySelector("[data-pri-group-count]").textContent;
            const totalFiltered = doc.getElementById("nb-pri-toc-total").textContent;
            doc.getElementById("nb-pri-nav-reset").click();
            const totalReset = doc.getElementById("nb-pri-toc-total").textContent;

            // Toggling AI group persists to sessionStorage
            aiGrp.querySelector(".nb-bp-toc__toggle").click();
            const persisted = JSON.parse(sessionStorage.getItem("nb_v2_pri_open_groups_v1") || "{}");

            // Quick-Nav highlights Kubernetes top btn, OpenShift subtrigger, and /ocp5/ link
            const qnK8sActive = doc.querySelector("[popovertarget='nb-pop-k8s']").classList.contains("is-active");
            const qnOcpSubActive = doc.querySelector("[popovertarget='nb-pop-ocp']").classList.contains("is-active");
            const qnOcpLinkActive = doc.querySelector("#nb-pop-ocp").querySelector("a").classList.contains("is-active");
            const qnGuideActive = doc.querySelector("[popovertarget='nb-pop-guide']").classList.contains("is-active");

            // Blueprints page highlights ONLY Blueprints button (score 4 > Portal Guide score 1)
            const bpEnv = createEnv("https://nubenetes.com/blueprints/", """ + json.dumps(nav_and_qn_html) + """);
            const bpBtnActive = bpEnv.doc.querySelector("[popovertarget='nb-pop-blueprints']").classList.contains("is-active");
            const bpGuideActive = bpEnv.doc.querySelector("[popovertarget='nb-pop-guide']").classList.contains("is-active");

            return {
              hasTwinClass, zoneTexts, totalText, ocpActive, aiCountFiltered,
              totalFiltered, totalReset, persistedAi: Boolean(persisted.AI),
              qnK8sActive, qnOcpSubActive, qnOcpLinkActive, qnGuideActive,
              bpBtnActive, bpGuideActive
            };
            """
        )
        self.assertTrue(res["hasTwinClass"])
        self.assertEqual(res["zoneTexts"], ["Quick Access", "Dimensions"])
        self.assertEqual(res["totalText"], "7")
        self.assertTrue(res["ocpActive"])
        self.assertEqual(res["aiCountFiltered"], "1")
        self.assertEqual(res["totalFiltered"], "1")
        self.assertEqual(res["totalReset"], "7")
        self.assertTrue(res["persistedAi"])
        self.assertTrue(res["qnK8sActive"])
        self.assertTrue(res["qnOcpSubActive"])
        self.assertTrue(res["qnOcpLinkActive"])
        self.assertFalse(res["qnGuideActive"])
        self.assertTrue(res["bpBtnActive"])
        self.assertFalse(res["bpGuideActive"])

    def test_wave6_start_here_tracks_toggle_and_decision_matrix_filter(self) -> None:
        """Wave 6: Expand/Collapse all tracks toggle stays synced, and Quick Decision Matrix filters live."""
        html_fixture = """
        <div class="nb-start-tracks-wrap">
          <div class="nb-start-tracks-bar">
            <button type="button" id="nb-start-tracks-toggle" aria-expanded="false">Expand all 2 tracks</button>
          </div>
          <div class="nb-start-tracks-grid">
            <article class="nb-start-track" data-start-track="1">
              <details class="nb-start-track__details"><summary>Browse 1</summary><ul><li><a href="#a">A</a></li></ul></details>
            </article>
            <article class="nb-start-track" data-start-track="2">
              <details class="nb-start-track__details"><summary>Browse 2</summary><ul><li><a href="#b">B</a></li></ul></details>
            </article>
          </div>
        </div>
        <details class="devops-stack-details">
          <summary>Quick Decision Matrix</summary>
          <div id="nb-dm-controls">
            <input id="nb-dm-search" type="search" />
            <button type="button" id="nb-dm-clear" hidden>&times;</button>
            <span id="nb-dm-status">Showing <strong>3</strong> of 3 scenarios</span>
            <button type="button" id="nb-dm-reset" hidden>Reset</button>
          </div>
          <p id="nb-dm-empty" hidden>No matches</p>
          <table>
            <tbody>
              <tr><td>Exiting VMware vSphere 8</td><td>OCP Virt</td><td>Plan MTV migration</td></tr>
              <tr><td>RAG demo fails security</td><td>AWS RAG</td><td>Hybrid retrieval evals</td></tr>
              <tr><td>Azure Feb 2027 price hikes</td><td>Azure FinOps</td><td>Resize retiring VMs</td></tr>
            </tbody>
          </table>
        </details>
        """
        res = self._run_node_harness(
            """
            const { doc } = createEnv("https://nubenetes.com/", """ + json.dumps(html_fixture) + """);
            const toggle = doc.getElementById("nb-start-tracks-toggle");
            const dList = doc.querySelector(".nb-start-tracks-wrap").querySelectorAll("details");

            // Expand all
            toggle.click();
            const expandedAll = dList.every(d => d.open);
            const expandedLabel = toggle.textContent;
            const expandedAria = toggle.getAttribute("aria-expanded");

            // Manually closing one track resets toggle label to Expand
            dList[0].open = false;
            dList[0].dispatchEvent({ type: "toggle" });
            const partialLabel = toggle.textContent;
            const partialAria = toggle.getAttribute("aria-expanded");

            // Decision Matrix filter
            const dmInput = doc.getElementById("nb-dm-search");
            const dmRows = doc.querySelector("tbody").querySelectorAll("tr");
            const dmStatus = doc.getElementById("nb-dm-status");
            const dmEmpty = doc.getElementById("nb-dm-empty");
            const dmClear = doc.getElementById("nb-dm-clear");
            const dmReset = doc.getElementById("nb-dm-reset");

            dmInput.value = "vmware";
            dmInput.dispatchEvent({ type: "input" });
            const hitVisible = dmRows.filter(r => !r.hidden).length;
            const hitStatus = dmStatus.textContent;
            const clearShown = !dmClear.hidden && !dmReset.hidden;

            dmInput.value = "nonexistent-xyz";
            dmInput.dispatchEvent({ type: "input" });
            const zeroVisible = dmRows.filter(r => !r.hidden).length;
            const emptyShown = !dmEmpty.hidden;

            // Escape clears filter
            dmInput.dispatchEvent({ type: "keydown", key: "Escape", preventDefault() {} });
            const escVisible = dmRows.filter(r => !r.hidden).length;
            const escEmptyHidden = dmEmpty.hidden;

            // Reset button also clears
            dmInput.value = "azure";
            dmInput.dispatchEvent({ type: "input" });
            const azureVisible = dmRows.filter(r => !r.hidden).length;
            dmReset.click();
            const resetVisible = dmRows.filter(r => !r.hidden).length;

            return {
              expandedAll, expandedLabel, expandedAria, partialLabel, partialAria,
              hitVisible, hitStatus, clearShown, zeroVisible, emptyShown,
              escVisible, escEmptyHidden, azureVisible, resetVisible
            };
            """
        )
        self.assertTrue(res["expandedAll"])
        self.assertEqual(res["expandedLabel"], "Collapse all 2 tracks")
        self.assertEqual(res["expandedAria"], "true")
        self.assertEqual(res["partialLabel"], "Expand all 2 tracks")
        self.assertEqual(res["partialAria"], "false")
        self.assertEqual(res["hitVisible"], 1)
        self.assertIn("1", res["hitStatus"])
        self.assertTrue(res["clearShown"])
        self.assertEqual(res["zeroVisible"], 0)
        self.assertTrue(res["emptyShown"])
        self.assertEqual(res["escVisible"], 3)
        self.assertTrue(res["escEmptyHidden"])
        self.assertEqual(res["azureVisible"], 1)
        self.assertEqual(res["resetVisible"], 3)

    def test_query_dsl_meta_push_freshness_and_multi_era_facets(self):
        year = datetime.datetime.now().year
        html = f"""
        <h1>Kubernetes</h1>
        <h2>Core</h2>
        <ul>
          <li><strong>({year - 7})</strong> <a href="https://github.com/org/k8s-core">Cilium Core</a> <span class="md-tag md-tag--success" title="Last GitHub push: {year - 1}-12-01">🟢 {year - 1}-12</span> <span class="md-tag">⭐ 22k</span> <span class="md-tag">⚖️ Apache-2.0</span> <span class="md-tag">[CNCF GRADUATED]</span> 🌟🌟🌟🌟🌟<span class="v2-item-meta" hidden data-year="{year - 7}" data-pushed="{year - 1}-12" data-added="{year - 1}-10-01" data-stars="22000" data-impact="5" data-lic="Apache-2.0" data-lic-kind="permissive" data-cncf="graduated" data-archived="0" data-level="architect" data-type="tool"></span></li>
          <li><strong>({year - 4})</strong> <a href="https://github.com/org/mid-era">Mid Era Vault Clone</a> <span class="md-tag">⭐ 12.5k</span> <span class="md-tag">⚖️ BSL-1.1</span> <span class="md-tag">[ENTERPRISE-STABLE]</span> 🌟🌟🌟🌟<span class="v2-item-meta" hidden data-year="{year - 4}" data-pushed="" data-added="2023-06" data-stars="12500" data-impact="4" data-lic="BSL-1.1" data-lic-kind="restrictive" data-cncf="" data-archived="0" data-level="intermediate" data-type="tool"></span></li>
          <li><strong>({year - 8})</strong> <a href="https://example.com/classic-doc">Classic Paper</a> <span class="md-tag">[GUIDE]</span> 🌟🌟🌟<span class="v2-item-meta" hidden data-year="{year - 8}" data-pushed="" data-added="2020-01" data-stars="" data-impact="3" data-lic="" data-lic-kind="" data-cncf="" data-archived="0" data-level="intermediate" data-type="guide"></span></li>
          <li><strong>({year - 7})</strong> <a href="https://github.com/org/old-arch">Archived Demo</a> <span class="md-tag">📦 ARCHIVED</span> <span class="md-tag">[ARCHIVED]</span><span class="v2-item-meta" hidden data-year="{year - 7}" data-pushed="" data-added="2020-01" data-stars="10" data-impact="2" data-lic="MIT" data-lic-kind="permissive" data-cncf="" data-archived="1" data-level="beginner" data-type="tool"></span></li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { doc, content } = createEnv(
              "https://nubenetes.com/kubernetes/",
              """ + json.dumps(html) + """
            );
            const visTitles = () => content.querySelectorAll("ul > li")
              .filter(li => !li.classList.contains("v2-filtered-hidden"))
              .map(li => li.querySelector("a").textContent);

            const hasSelect = Boolean(content.querySelector(".v2-filter-container select"));
            const hasDslBtn = Boolean(content.querySelector(".v2-dsl-help-btn"));

            // 1. Fresh matches Cilium Core via active GitHub push even though published 7y ago!
            content.querySelector('.v2-pill[data-filter="FRESH"]').click();
            const freshVis = visTitles();

            // 2. Active Code matches Cilium Core
            content.querySelector(".v2-reset-btn").click();
            content.querySelector('.v2-pill[data-filter="ACTIVE-CODE"]').click();
            const activeVis = visTitles();

            // 3. Multi-era OR: ERA-MID + ERA-CLASSIC
            content.querySelector(".v2-reset-btn").click();
            content.querySelector('.v2-pill[data-filter="ERA-MID"]').click();
            content.querySelector('.v2-pill[data-filter="ERA-CLASSIC"]').click();
            const multiEraVis = visTitles();

            // 4. Restrictive license facet
            content.querySelector(".v2-reset-btn").click();
            content.querySelector('.v2-pill[data-filter="RESTRICTIVE-LIC"]').click();
            const restVis = visTitles();

            // 5. Query DSL: stars:>=10k license:permissive -archived
            content.querySelector(".v2-reset-btn").click();
            const search = content.querySelector("#v2-search-input");
            search.value = "stars:>=10k license:permissive -archived";
            search.dispatchEvent({ type: "input", target: search });
            const dslVis = visTitles();

            // 6. Query DSL: arbitrary year range
            search.value = "year:""" + str(year - 5) + ".." + str(year - 3) + """";
            search.dispatchEvent({ type: "input", target: search });
            const rangeVis = visTitles();

            // 7. DSL helper chip appends token
            search.value = "";
            search.dispatchEvent({ type: "input", target: search });
            const chip = content.querySelector('.v2-dsl-chip[data-dsl-insert="cncf:graduated"]');
            if (chip) chip.click();
            const chipVis = visTitles();

            return { hasSelect, hasDslBtn, freshVis, activeVis, multiEraVis, restVis, dslVis, rangeVis, chipVis };
            """
        )
        self.assertFalse(res["hasSelect"])
        self.assertTrue(res["hasDslBtn"])
        self.assertEqual(res["freshVis"], ["Cilium Core"])
        self.assertEqual(res["activeVis"], ["Cilium Core"])
        self.assertEqual(res["multiEraVis"], ["Mid Era Vault Clone", "Classic Paper", "Archived Demo"])
        self.assertEqual(res["restVis"], ["Mid Era Vault Clone"])
        self.assertEqual(res["dslVis"], ["Cilium Core"])
        self.assertEqual(res["rangeVis"], ["Mid Era Vault Clone"])
        self.assertEqual(res["chipVis"], ["Cilium Core"])

    def test_topic_map_heatmap_metric_lenses_and_blueprint_sort(self):
        tm_html = """
        <h1>Topic Map</h1>
        <div class="nb-tm-controls">
          <div class="nb-hub-controls__top">
            <input id="nb-tm-search" class="v2-search-input" />
            <button id="nb-tm-clear" hidden></button>
            <strong id="nb-tm-visible">2</strong>
            <strong id="nb-tm-total">2</strong>
            <button id="nb-tm-reset" hidden></button>
          </div>
          <div class="nb-tm-metric-bar" role="toolbar">
            <button type="button" class="v2-seg-btn" data-tm-metric="volume" aria-pressed="true">Total Resources</button>
            <button type="button" class="v2-seg-btn" data-tm-metric="fresh" aria-pressed="false">Freshness %</button>
            <button type="button" class="v2-seg-btn" data-tm-metric="cncf" aria-pressed="false">CNCF Density</button>
            <button type="button" class="v2-seg-btn" data-tm-metric="blueprints" aria-pressed="false">Blueprints</button>
          </div>
          <div class="nb-tm-pills">
            <button data-tm-dim="all" class="v2-pill active" aria-pressed="true">All <span class="v2-pill-count">2</span></button>
          </div>
        </div>
        <div class="topic-heatmap">
          <div class="topic-heatmap__legend"><span id="nb-tm-legend-lo">Fewer</span><span id="nb-tm-legend-hi">More</span></div>
          <div class="topic-heatmap__row" data-dim="AI">
            <a class="topic-heatcell th-6" href="/ai-agents-mcp/" data-dim="AI" data-count="500" data-fresh="400" data-fresh-pct="80" data-cncf="2" data-bps="13"><span class="topic-heatcell__n">500</span></a>
            <a class="topic-heatcell th-2" href="/legacy-cat/" data-dim="AI" data-count="10" data-fresh="0" data-fresh-pct="0" data-cncf="0" data-bps="0"><span class="topic-heatcell__n">10</span></a>
          </div>
        </div>
        """
        res = self._run_node_harness(
            """
            const { doc, history, content } = createEnv("https://nubenetes.com/topic-map/", """ + json.dumps(tm_html) + """);
            const nums = () => content.querySelectorAll(".topic-heatcell__n").map(el => el.textContent);
            const volNums = nums();
            content.querySelector('[data-tm-metric="fresh"]').click();
            const freshNums = nums();
            const freshUrl = history.lastUrl;
            content.querySelector('[data-tm-metric="cncf"]').click();
            const cncfNums = nums();
            content.querySelector('[data-tm-metric="blueprints"]').click();
            const bpNums = nums();
            return { volNums, freshNums, freshUrl, cncfNums, bpNums };
            """
        )
        self.assertEqual(res["volNums"], ["500", "10"])
        self.assertEqual(res["freshNums"], ["80%", "0%"])
        self.assertIn("metric=fresh", res["freshUrl"])
        self.assertEqual(res["cncfNums"], ["2 CNCF", "0"])
        self.assertEqual(res["bpNums"], ["13 BP", "0"])

        bp_html = """
        <h1>Visual Architecture Blueprints Gallery</h1>
        <div class="nb-bp-gallery">
          <select id="nb-bp-track"><option value="all" selected>All</option></select>
          <select id="nb-bp-category"><option value="all" selected>All</option></select>
          <select id="nb-bp-sort"><option value="track" selected>Track</option><option value="newest">Newest</option><option value="az">AZ</option></select>
          <button id="nb-bp-reset" hidden></button>
          <div id="nb-bp-empty" hidden></div>
          <strong id="nb-bp-visible">2</strong>
          <section class="nb-bp-track-section" data-track-section="1">
            <span class="nb-bp-track-count">2</span>
            <div class="nb-bp-grid">
              <article class="nb-bp-card" data-track="1" data-cat="k8s" data-bp-order="1" data-bp-title="Zebra Arch" data-tags="" data-search="zebra"></article>
              <article class="nb-bp-card" data-track="1" data-cat="k8s" data-bp-order="2" data-bp-title="Alpha Arch" data-tags="" data-search="alpha"></article>
            </div>
          </section>
        </div>
        """
        bp_res = self._run_node_harness(
            """
            const { content, history } = createEnv("https://nubenetes.com/blueprints/", """ + json.dumps(bp_html) + """);
            const sortSel = content.querySelector("#nb-bp-sort");
            const orderTitles = () => content.querySelectorAll(".nb-bp-card").map(c => c.getAttribute("data-bp-title"));
            const initial = orderTitles();
            sortSel.value = "newest";
            sortSel.dispatchEvent({ type: "change" });
            const newest = orderTitles();
            const newestUrl = history.lastUrl;
            sortSel.value = "az";
            sortSel.dispatchEvent({ type: "change" });
            const az = orderTitles();
            return { initial, newest, newestUrl, az };
            """
        )
        self.assertEqual(bp_res["initial"], ["Zebra Arch", "Alpha Arch"])
        self.assertEqual(bp_res["newest"], ["Alpha Arch", "Zebra Arch"])
        self.assertIn("sort=newest", bp_res["newestUrl"])
        self.assertEqual(bp_res["az"], ["Alpha Arch", "Zebra Arch"])

    def test_universal_years_popover_horizons_ranges_basis_and_dsl(self):
        year = datetime.datetime.now().year
        html = f"""
        <h1>Kubernetes</h1>
        <h2>Timeline</h2>
        <ul>
          <li><strong>({year})</strong> <a href="https://example.com/y0">Current Tool</a> <span class="v2-item-meta" hidden data-year="{year}" data-pushed="{year}-01" data-stars="" data-impact="5" data-lic="" data-lic-kind="" data-cncf="" data-archived="0"></span></li>
          <li><strong>({year - 6})</strong> <a href="https://github.com/org/y-push">Active Old Repo</a> <span class="md-tag md-tag--success" title="Last GitHub push: {year - 1}-11-01">🟢 {year - 1}-11</span> <span class="v2-item-meta" hidden data-year="{year - 6}" data-pushed="{year - 1}-11" data-stars="5000" data-impact="5" data-lic="Apache-2.0" data-lic-kind="permissive" data-cncf="" data-archived="0"></span></li>
          <li><strong>({year - 3})</strong> <a href="https://example.com/y3">Three Year Tool</a> <span class="v2-item-meta" hidden data-year="{year - 3}" data-pushed="" data-stars="" data-impact="4" data-lic="" data-lic-kind="" data-cncf="" data-archived="0"></span></li>
          <li><strong>({year - 4})</strong> <a href="https://example.com/y4">Four Year Tool</a> <span class="v2-item-meta" hidden data-year="{year - 4}" data-pushed="" data-stars="" data-impact="4" data-lic="" data-lic-kind="" data-cncf="" data-archived="0"></span></li>
          <li><strong>({year - 5})</strong> <a href="https://example.com/y5">Five Year Tool</a> <span class="v2-item-meta" hidden data-year="{year - 5}" data-pushed="" data-stars="" data-impact="3" data-lic="" data-lic-kind="" data-cncf="" data-archived="0"></span></li>
          <li><a href="https://example.com/undated">Undated Tool</a> <span class="v2-item-meta" hidden data-year="" data-pushed="" data-stars="" data-impact="3" data-lic="" data-lic-kind="" data-cncf="" data-archived="0"></span></li>
        </ul>
        """
        res = self._run_node_harness(
            """
            const { history, content } = createEnv(
              "https://nubenetes.com/kubernetes/",
              """ + json.dumps(html) + """
            );
            const vis = () => content.querySelectorAll("ul > li")
              .filter(li => !li.classList.contains("v2-filtered-hidden"))
              .map(li => li.querySelector("a").textContent);

            const hasSelect = Boolean(content.querySelector(".v2-filter-container select"));
            const btnLabel = () => content.querySelector(".v2-years-btn__label").textContent;

            // Preset: Last 1y (effective year includes Active Old Repo via push!)
            content.querySelector('[data-yr-preset="1y"]').click();
            const last1yEff = vis();
            const lbl1y = btnLabel();

            // Switch Date Basis -> Published Only: Active Old Repo drops out!
            content.querySelector('[data-yr-mode="pub"]').click();
            const last1yPub = vis();
            const url1yPub = history.lastUrl;

            // Preset: Last 3y (Published Only)
            content.querySelector('[data-yr-preset="3y"]').click();
            const last3yPub = vis();

            // Preset: Last 4y (Published Only)
            content.querySelector('[data-yr-preset="4y"]').click();
            const last4yPub = vis();

            // Custom Range [year-5 .. year-3] (Effective)
            content.querySelector('[data-yr-mode="eff"]').click();
            const yMin = content.querySelector("#v2-year-min");
            const yMax = content.querySelector("#v2-year-max");
            yMin.value = String(""" + str(year - 5) + """);
            yMin.dispatchEvent({ type: "input", target: yMin });
            yMax.value = String(""" + str(year - 3) + """);
            yMax.dispatchEvent({ type: "input", target: yMax });
            const customRange = vis();
            const lblRange = btnLabel();

            // Include Undated toggle adds Undated Tool
            content.querySelector("#v2-year-inc-undated").click();
            const customWithUndated = vis();

            // Reset & test Query DSL last:3y and hyphen range year:Y-Y and pub:Y-Y
            content.querySelector(".v2-reset-btn").click();
            const search = content.querySelector("#v2-search-input");
            search.value = "last:3y";
            search.dispatchEvent({ type: "input", target: search });
            const dslLast3y = vis();

            search.value = "year:""" + str(year - 5) + "-" + str(year - 4) + """";
            search.dispatchEvent({ type: "input", target: search });
            const dslHyphen = vis();

            search.value = "pub:""" + str(year - 6) + "-" + str(year - 5) + """";
            search.dispatchEvent({ type: "input", target: search });
            const dslPubHyphen = vis();

            return {
              hasSelect, last1yEff, lbl1y, last1yPub, url1yPub,
              last3yPub, last4yPub, customRange, lblRange, customWithUndated,
              dslLast3y, dslHyphen, dslPubHyphen
            };
            """
        )
        self.assertFalse(res["hasSelect"])
        self.assertEqual(res["last1yEff"], ["Current Tool", "Active Old Repo"])
        self.assertIn("Last 1y", res["lbl1y"])
        self.assertEqual(res["last1yPub"], ["Current Tool"])
        self.assertIn("ymode=pub", res["url1yPub"])
        self.assertEqual(res["last3yPub"], ["Current Tool", "Three Year Tool"])
        self.assertEqual(res["last4yPub"], ["Current Tool", "Three Year Tool", "Four Year Tool"])
        self.assertEqual(res["customRange"], ["Three Year Tool", "Four Year Tool", "Five Year Tool"])
        self.assertIn(f"{year - 5}–{year - 3}", res["lblRange"])
        self.assertIn("Undated Tool", res["customWithUndated"])
        self.assertEqual(res["dslLast3y"], ["Current Tool", "Active Old Repo", "Three Year Tool"])
        self.assertEqual(res["dslHyphen"], ["Four Year Tool", "Five Year Tool"])
        self.assertEqual(res["dslPubHyphen"], ["Active Old Repo", "Five Year Tool"])

        # URL hydration: ?last=3y directly initializes the range
        hyd = self._run_node_harness(
            """
            const { content } = createEnv(
              "https://nubenetes.com/kubernetes/?last=3y",
              """ + json.dumps(html) + """
            );
            return content.querySelectorAll("ul > li")
              .filter(li => !li.classList.contains("v2-filtered-hidden"))
              .map(li => li.querySelector("a").textContent);
            """
        )
        self.assertEqual(hyd, ["Current Tool", "Active Old Repo", "Three Year Tool"])


if __name__ == "__main__":
    unittest.main()

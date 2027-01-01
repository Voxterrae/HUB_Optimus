import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const htmlPath = resolve(root, "site/neural/index.html");
const cssPath = resolve(root, "site/neural/styles.css");
const appPath = resolve(root, "site/neural/app.js");
const html = readFileSync(htmlPath, "utf8");
const css = readFileSync(cssPath, "utf8");
const app = readFileSync(appPath, "utf8");

assert.match(html, /<html lang="es">/, "HTML language must be declared");
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
assert.equal(new Set(ids).size, ids.length, "HTML IDs must be unique");

for (const asset of ["./styles.css", "./app.js"]) {
  assert.ok(existsSync(resolve(root, "site/neural", asset)), `Missing local asset: ${asset}`);
}
for (const match of app.matchAll(/\$\("([^"]+)"\)/g)) {
  assert.ok(ids.includes(match[1]), `JavaScript references missing HTML id: ${match[1]}`);
}

assert.doesNotMatch(app, /\b(fetch|XMLHttpRequest|WebSocket|EventSource|localStorage|sessionStorage|indexedDB)\b/,
  "Demo must not perform network I/O or browser persistence");
assert.doesNotMatch(css, /@import\s+url\(|url\(\s*["']?https?:/i,
  "Stylesheet must not import remote assets");
assert.match(app, /status:"unknown"/, "Unknown state must be represented explicitly");
assert.match(app, /records\.filter\(r => r\.status === "unknown"\)/,
  "Unknown metric must be derived from the evidence projection");

class FakeElement {
  constructor(id = "") {
    this.id = id;
    this.listeners = {};
    this.dataset = {};
    this.value = id === "status-filter" ? "all" : "";
    this.textContent = "";
    this.hidden = false;
    this.children = [];
    this.className = "";
    this.rows = [];
    this._innerHTML = "";
  }
  set innerHTML(value) {
    this._innerHTML = value;
    if (this.id === "evidence-rows") {
      this.rows = [...value.matchAll(/<tr data-id="([^"]+)" class="([^"]*)"/g)].map(match => {
        const row = new FakeElement();
        row.dataset.id = match[1];
        row.className = match[2];
        return row;
      });
    }
  }
  get innerHTML() { return this._innerHTML; }
  addEventListener(type, callback) {
    (this.listeners[type] ||= []).push(callback);
  }
  dispatch(type, event = {}) {
    for (const callback of this.listeners[type] || []) callback(event);
  }
  prepend(child) { this.children.unshift(child); }
  focus() {}
}

class FakeDocument {
  constructor() {
    this.elements = new Map(ids.map(id => [id, new FakeElement(id)]));
  }
  getElementById(id) { return this.elements.get(id) || null; }
  createElement() { return new FakeElement(); }
  querySelectorAll(selector) {
    return selector === "#evidence-rows tr"
      ? (this.elements.get("evidence-rows")?.rows || [])
      : [];
  }
}

const document = new FakeDocument();
vm.runInNewContext(app, { document, structuredClone, Date });

const el = id => document.getElementById(id);
const click = id => el(id).dispatch("click");
const assertText = (id, expected) =>
  assert.equal(el(id).textContent, expected, `${id} projection mismatch`);

assertText("valid-count", "04");
assertText("unknown-count", "01");
assertText("stream-total", "4 EVENTS");
assert.equal(el("evidence-rows").rows.length, 4);

click("emit-timeout");
assertText("valid-count", "05");
assertText("unknown-count", "02");
assertText("detail-status", "Unknown");
assertText("stream-total", "5 EVENTS");

click("emit-duplicate");
assertText("valid-count", "05");
assertText("duplicate-count", "01");
assertText("stream-total", "6 EVENTS");

click("emit-invalid");
assertText("valid-count", "05");
assertText("invalid-count", "01");
assertText("stream-total", "7 EVENTS");

el("search-input").value = "no-such-reference";
el("search-input").dispatch("input");
assert.equal(el("evidence-rows").rows.length, 0);
assertText("detail-title", "Sin selección");

el("search-input").value = "";
el("status-filter").value = "unknown";
el("status-filter").dispatch("change");
assert.equal(el("evidence-rows").rows.length, 2);
assertText("detail-status", "Unknown");

click("rebuild");
assertText("unknown-count", "02");

click("reset-lab");
assertText("valid-count", "04");
assertText("unknown-count", "01");
assertText("duplicate-count", "00");
assertText("invalid-count", "00");
assertText("stream-total", "4 EVENTS");
assert.equal(el("evidence-rows").rows.length, 4);

console.log("Neural Web static and interaction smoke checks: PASS");

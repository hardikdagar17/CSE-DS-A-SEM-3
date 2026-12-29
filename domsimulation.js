"use strict";

/**
 * A mini DOM built from scratch for Node.js:
 * tree editing, attributes, classes, selectors,
 * event capture and bubbling, and HTML rendering.
 */

const VOID_TAGS = new Set(["br", "hr", "img", "input", "meta", "link"]);

const escapeHTML = (text) =>
  String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");

// ---------- Events ----------
class SimEvent {
  constructor(type, { bubbles = true, detail = null } = {}) {
    this.type = type;
    this.bubbles = bubbles;
    this.detail = detail;
    this.target = null;
    this.currentTarget = null;
    this.stopped = false;
    this.defaultPrevented = false;
  }

  stopPropagation() {
    this.stopped = true;
  }

  preventDefault() {
    this.defaultPrevented = true;
  }
}

// ---------- Base node ----------
class SimNode {
  parent = null;
  children = [];

  appendChild(child) {
    for (let node = this; node; node = node.parent) {
      if (node === child) throw new Error("Cannot append a node inside itself");
    }
    child.remove();
    child.parent = this;
    this.children.push(child);
    return child;
  }

  insertBefore(child, reference) {
    if (child === reference) return child;
    if (!this.children.includes(reference)) throw new Error("Reference not found");
    this.appendChild(child);
    this.children.pop();
    this.children.splice(this.children.indexOf(reference), 0, child);
    return child;
  }

  remove() {
    if (!this.parent) return;
    const siblings = this.parent.children;
    siblings.splice(siblings.indexOf(this), 1);
    this.parent = null;
  }
}

class SimText extends SimNode {
  constructor(text) {
    super();
    this.text = String(text);
  }

  get textContent() {
    return this.text;
  }

  render(depth = 0) {
    return "  ".repeat(depth) + escapeHTML(this.text);
  }
}

// ---------- Element ----------
class SimElement extends SimNode {
  #attributes = new Map();
  #listeners = new Map();

  constructor(tagName) {
    super();
    this.tagName = tagName.toLowerCase();
  }

  // Attributes
  setAttribute(name, value) {
    this.#attributes.set(name, String(value));
  }

  getAttribute(name) {
    return this.#attributes.get(name) ?? null;
  }

  removeAttribute(name) {
    this.#attributes.delete(name);
  }

  get id() {
    return this.getAttribute("id") ?? "";
  }

  // Classes
  get classList() {
    const read = () => new Set((this.getAttribute("class") ?? "").split(" ").filter(Boolean));
    const write = (set) => this.setAttribute("class", [...set].join(" "));
    return {
      contains: (name) => read().has(name),
      add: (name) => write(read().add(name)),
      remove: (name) => {
        const set = read();
        set.delete(name);
        write(set);
      },
      toggle: (name) => {
        const set = read();
        const added = !set.delete(name);
        if (added) set.add(name);
        write(set);
        return added;
      }
    };
  }

  // Text
  get textContent() {
    return this.children.map((child) => child.textContent).join("");
  }

  set textContent(value) {
    [...this.children].forEach((child) => child.remove());
    this.appendChild(new SimText(value));
  }

  // Selectors: tag, #id, .class, combined, and descendants ("ul li.done")
  #matchesSimple(selector) {
    const parts = selector.match(/[#.]?[\w-]+/g) ?? [];
    return parts.length > 0 && parts.every((part) => {
      if (part.startsWith("#")) return this.id === part.slice(1);
      if (part.startsWith(".")) return this.classList.contains(part.slice(1));
      return this.tagName === part;
    });
  }

  matches(selector) {
    const chain = selector.trim().split(/\s+/);
    if (!this.#matchesSimple(chain.pop())) return false;
    let node = this.parent;
    while (chain.length && node) {
      if (node.#matchesSimple(chain.at(-1))) chain.pop();
      node = node.parent;
    }
    return chain.length === 0;
  }

  querySelectorAll(selector) {
    const found = [];
    const walk = (node) => {
      for (const child of node.children) {
        if (!(child instanceof SimElement)) continue;
        if (child.matches(selector)) found.push(child);
        walk(child);
      }
    };
    walk(this);
    return found;
  }

  querySelector(selector) {
    return this.querySelectorAll(selector)[0] ?? null;
  }

  // Events
  addEventListener(type, handler, { capture = false, once = false } = {}) {
    const list = this.#listeners.get(type) ?? [];
    list.push({ handler, capture, once });
    this.#listeners.set(type, list);
  }

  removeEventListener(type, handler, { capture = false } = {}) {
    const list = this.#listeners.get(type) ?? [];
    this.#listeners.set(
      type,
      list.filter((item) => item.handler !== handler || item.capture !== capture)
    );
  }

  #fire(event, capture) {
    event.currentTarget = this;
    for (const item of [...(this.#listeners.get(event.type) ?? [])]) {
      if (item.capture !== capture) continue;
      if (item.once) this.removeEventListener(event.type, item.handler, { capture });
      item.handler.call(this, event);
    }
  }

  dispatchEvent(event) {
    event.target = this;
    event.stopped = false;
    const path = [];
    for (let node = this.parent; node; node = node.parent) path.push(node);

    // 1. Capture: root down to the parent
    for (const node of [...path].reverse()) {
      if (event.stopped) break;
      node.#fire(event, true);
    }
    // 2. Target
    if (!event.stopped) {
      this.#fire(event, true);
      this.#fire(event, false);
    }
    // 3. Bubble: parent up to the root
    for (const node of path) {
      if (event.stopped || !event.bubbles) break;
      node.#fire(event, false);
    }
    return !event.defaultPrevented;
  }

  click() {
    return this.dispatchEvent(new SimEvent("click"));
  }

  render(depth = 0) {
    const pad = "  ".repeat(depth);
    const attributes = [...this.#attributes]
      .map(([name, value]) => ` ${name}="${escapeHTML(value)}"`)
      .join("");
    const open = `${pad}<${this.tagName}${attributes}>`;
    if (VOID_TAGS.has(this.tagName)) return open;
    const inner = this.children.map((child) => child.render(depth + 1)).join("\n");
    return `${open}\n${inner}\n${pad}</${this.tagName}>`;
  }
}

// ---------- Helper ----------
function h(tag, attributes = {}, ...children) {
  const element = new SimElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    element.setAttribute(name, value);
  }
  for (const child of children) {
    element.appendChild(child instanceof SimNode ? child : new SimText(child));
  }
  return element;
}

module.exports = { SimEvent, SimNode, SimText, SimElement, h };

// ---------- Demo: a to-do list ----------
function demo() {
  const list = h("ul", { id: "todos" });
  const app = h("div", { id: "app" }, h("h1", {}, "To-do"), list);

  const addTask = (title) => list.appendChild(h("li", { class: "task" }, title));
  ["Study DOM", "Push to GitHub", "Revise DSA"].forEach(addTask);

  // Event delegation: one listener handles every task
  list.addEventListener("click", (event) => {
    const done = event.target.classList.toggle("done");
    console.log(`${event.target.textContent}: ${done ? "done" : "pending"}`);
  });

  app.addEventListener("click", () => console.log("capture at app"), { capture: true });

  const tasks = app.querySelectorAll("ul li.task");
  tasks[0].click();
  tasks[1].click();
  tasks[1].click();

  list.insertBefore(tasks[2], tasks[0]);
  console.log(`Completed: ${app.querySelectorAll("li.done").length}`);
  console.log(app.render());
}

if (require.main === module) demo();

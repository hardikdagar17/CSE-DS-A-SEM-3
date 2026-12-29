"use strict";

/**
 * MegaEmitter: an event emitter built from scratch.
 * Supports priorities, wildcards, once, middleware, async emit,
 * waitFor with timeout, history and replay.
 */
class MegaEmitter {
  #listeners = new Map();
  #middleware = [];
  #history = [];
  #stats = new Map();

  constructor({ historyLimit = 50, maxListeners = 10 } = {}) {
    this.historyLimit = historyLimit;
    this.maxListeners = maxListeners;
  }

  // ---------- Subscribing ----------

  on(event, handler, { priority = 0, once = false } = {}) {
    if (typeof event !== "string" || !event) {
      throw new TypeError("Event name must be a non-empty string");
    }
    if (typeof handler !== "function") {
      throw new TypeError("Handler must be a function");
    }
    const list = this.#listeners.get(event) ?? [];
    list.push({ handler, priority, once });
    list.sort((a, b) => b.priority - a.priority);
    this.#listeners.set(event, list);
    if (list.length > this.maxListeners) {
      console.warn(`Possible leak: ${list.length} listeners on "${event}"`);
    }
    return () => this.off(event, handler);
  }

  once(event, handler, options = {}) {
    return this.on(event, handler, { ...options, once: true });
  }

  off(event, handler) {
    const list = this.#listeners.get(event);
    if (!list) return false;
    const index = list.findIndex((item) => item.handler === handler);
    if (index === -1) return false;
    list.splice(index, 1);
    if (list.length === 0) this.#listeners.delete(event);
    return true;
  }

  removeAll(event) {
    if (event === undefined) this.#listeners.clear();
    else this.#listeners.delete(event);
  }

  // ---------- Middleware ----------

  // A middleware gets (event, payload) and returns the new payload.
  // Returning undefined cancels the event.
  use(middleware) {
    this.#middleware.push(middleware);
    return this;
  }

  #applyMiddleware(event, payload) {
    let current = payload;
    for (const step of this.#middleware) {
      current = step(event, current);
      if (current === undefined) break;
    }
    return current;
  }

  // ---------- Matching ----------

  // "user:*" matches "user:login"; "*" matches everything.
  #matches(pattern, event) {
    if (pattern === event || pattern === "*") return true;
    if (pattern.endsWith(":*")) {
      return event.startsWith(pattern.slice(0, -1));
    }
    return false;
  }

  #collect(event) {
    const found = [];
    for (const [pattern, list] of this.#listeners) {
      if (!this.#matches(pattern, event)) continue;
      for (const item of list) found.push({ ...item, pattern });
    }
    return found.sort((a, b) => b.priority - a.priority);
  }

  // ---------- Emitting ----------

  #prepare(event, payload) {
    const data = this.#applyMiddleware(event, payload);
    if (data === undefined) return null;

    this.#history.push({ event, data, time: Date.now() });
    while (this.#history.length > this.historyLimit) this.#history.shift();
    this.#stats.set(event, (this.#stats.get(event) ?? 0) + 1);

    const targets = this.#collect(event);
    for (const item of targets) {
      if (item.once) this.off(item.pattern, item.handler);
    }
    return { data, targets };
  }

  #report(error, event) {
    if (event !== "error" && this.listenerCount("error") > 0) {
      this.emit("error", { error, event });
    } else {
      console.error(`Unhandled error in "${event}":`, error.message);
    }
  }

  emit(event, payload = null) {
    const job = this.#prepare(event, payload);
    if (!job) return false;
    for (const { handler } of job.targets) {
      try {
        handler(job.data, event);
      } catch (error) {
        this.#report(error, event);
      }
    }
    return job.targets.length > 0;
  }

  // Runs all handlers in parallel and waits for them.
  async emitAsync(event, payload = null) {
    const job = this.#prepare(event, payload);
    if (!job) return [];
    const tasks = job.targets.map(async ({ handler }) => handler(job.data, event));
    const results = await Promise.allSettled(tasks);
    for (const result of results) {
      if (result.status === "rejected") this.#report(result.reason, event);
    }
    return results;
  }

  // Resolves the next time the event fires.
  waitFor(event, timeout = 5000) {
    return new Promise((resolve, reject) => {
      const handler = (data) => {
        clearTimeout(timer);
        resolve(data);
      };
      const timer = setTimeout(() => {
        this.off(event, handler);
        reject(new Error(`Timed out waiting for "${event}"`));
      }, timeout);
      this.once(event, handler);
    });
  }

  // ---------- Inspection ----------

  listenerCount(event) {
    return this.#listeners.get(event)?.length ?? 0;
  }

  eventNames() {
    return [...this.#listeners.keys()];
  }

  stats() {
    return Object.fromEntries(this.#stats);
  }

  // Sends past matching events to a new handler.
  replay(pattern, handler) {
    for (const { event, data } of this.#history) {
      if (this.#matches(pattern, event)) handler(data, event);
    }
  }
}

module.exports = MegaEmitter;

// ---------- Demo: node EventEmitter.js ----------

async function demo() {
  const bus = new MegaEmitter();

  bus.use((event, data) => (data?.blocked ? undefined : data));
  bus.on("error", ({ event, error }) => console.log(`Caught in ${event}: ${error.message}`));
  bus.on("*", (_, event) => console.log(`[log] ${event}`), { priority: -1 });

  bus.on("user:login", (user) => console.log(`Welcome, ${user.name}`), { priority: 10 });
  bus.once("user:login", () => console.log("First login bonus"));
  bus.on("user:*", (_, event) => console.log(`User activity: ${event}`));

  bus.emit("user:login", { name: "Asha" });
  bus.emit("user:login", { name: "Ravi" });
  bus.emit("user:logout", { blocked: true }); // cancelled by middleware

  bus.on("order:new", () => {
    throw new Error("Payment failed");
  });
  bus.emit("order:new", { id: 1 });

  bus.on("report", async () => {
    await new Promise((done) => setTimeout(done, 100));
    console.log("Report generated");
  });
  await bus.emitAsync("report");

  setTimeout(() => bus.emit("ready", "Server is up"), 100);
  console.log(await bus.waitFor("ready"));

  bus.replay("user:*", (data) => console.log(`Replayed: ${data.name}`));
  console.table(bus.stats());
}

if (require.main === module) demo();

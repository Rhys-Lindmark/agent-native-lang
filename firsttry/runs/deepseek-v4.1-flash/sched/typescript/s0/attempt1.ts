import * as readline from "node:readline";

// Priority queue entry: lower "order" means earlier eligibility.
// We use a max-heap on priority, and for ties, a min-heap on order.
// Since JS has no built-in heap, we implement a binary heap.

interface Entry {
  name: string;
  priority: number; // can exceed 32-bit; use number (safe up to 2^53)
  order: number;    // eligibility order; smaller = earlier
}

// We need a comparator that gives "comes first in RUN order":
// higher priority first; if equal, smaller order first.
function comesBefore(a: Entry, b: Entry): boolean {
  if (a.priority !== b.priority) return a.priority > b.priority;
  return a.order < b.order;
}

class Heap {
  private data: Entry[] = [];

  size(): number {
    return this.data.length;
  }

  peek(): Entry | undefined {
    return this.data[0];
  }

  push(e: Entry): void {
    const d = this.data;
    d.push(e);
    let i = d.length - 1;
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (comesBefore(d[i], d[parent])) {
        const tmp = d[i];
        d[i] = d[parent];
        d[parent] = tmp;
        i = parent;
      } else {
        break;
      }
    }
  }

  pop(): Entry | undefined {
    const d = this.data;
    if (d.length === 0) return undefined;
    const top = d[0];
    const last = d.pop()!;
    if (d.length > 0) {
      d[0] = last;
      let i = 0;
      const n = d.length;
      for (;;) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let best = i;
        if (l < n && comesBefore(d[l], d[best])) best = l;
        if (r < n && comesBefore(d[r], d[best])) best = r;
        if (best === i) break;
        const tmp = d[i];
        d[i] = d[best];
        d[best] = tmp;
        i = best;
      }
    }
    return top;
  }
}

// We need to support BOOST: change a waiting task's priority and mark it eligible now.
// Since priority changes can reorder the heap arbitrarily, we use lazy deletion:
// we store entries in the heap, and keep a map name -> current entry (with a version).
// When we pop, we skip stale entries.
// But BOOST needs to find the task by name. We store a map name -> {priority, order, version}.
// Each entry in the heap carries a version. On BOOST, we increment version, update map,
// and push a new heap entry with the new priority and new order.
// On RUN/PEEK, we pop stale entries until top is current.

interface TaskState {
  priority: number;
  order: number;
  version: number;
}

const heap = new Heap();
const waiting = new Map<string, TaskState>();
let nextOrder = 0;
let versionCounter = 0;

// We need to store version in heap entries. Let's extend Entry.
interface HeapEntry extends Entry {
  version: number;
}

// But our Heap class uses Entry. Let's just make Entry have version.
// Redefine Entry to include version.

// Actually, simpler: make Entry include version from the start.

// Let's rewrite with version included.

// (Rewriting inline for clarity.)

interface E {
  name: string;
  priority: number;
  order: number;
  version: number;
}

function comesBeforeE(a: E, b: E): boolean {
  if (a.priority !== b.priority) return a.priority > b.priority;
  return a.order < b.order;
}

class Heap2 {
  private data: E[] = [];

  size(): number {
    return this.data.length;
  }

  peek(): E | undefined {
    return this.data[0];
  }

  push(e: E): void {
    const d = this.data;
    d.push(e);
    let i = d.length - 1;
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (comesBeforeE(d[i], d[parent])) {
        const tmp = d[i];
        d[i] = d[parent];
        d[parent] = tmp;
        i = parent;
      } else {
        break;
      }
    }
  }

  pop(): E | undefined {
    const d = this.data;
    if (d.length === 0) return undefined;
    const top = d[0];
    const last = d.pop()!;
    if (d.length > 0) {
      d[0] = last;
      let i = 0;
      const n = d.length;
      for (;;) {
        const l = 2 * i + 1;
        const r = 2 * i + 2;
        let best = i;
        if (l < n && comesBeforeE(d[l], d[best])) best = l;
        if (r < n && comesBeforeE(d[r], d[best])) best = r;
        if (best === i) break;
        const tmp = d[i];
        d[i] = d[best];
        d[best] = tmp;
        i = best;
      }
    }
    return top;
  }
}

const heap2 = new Heap2();
const waiting2 = new Map<string, TaskState>();
let nextOrder2 = 0;

function cleanTop(): E | undefined {
  for (;;) {
    const top = heap2.peek();
    if (top === undefined) return undefined;
    const state = waiting2.get(top.name);
    if (state !== undefined && state.version === top.version && state.priority === top.priority && state.order === top.order) {
      return top;
    }
    heap2.pop();
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false,
});

const out: string[] = [];

rl.on("line", (line: string) => {
  if (line.length === 0) return;
  const parts = line.split(" ");
  const cmd = parts[0];

  switch (cmd) {
    case "ADD": {
      const name = parts[1];
      const p = Number(parts[2]);
      if (waiting2.has(name)) {
        out.push("ERR");
      } else {
        const version = ++versionCounter;
        const order = nextOrder2++;
        waiting2.set(name, { priority: p, order, version });
        heap2.push({ name, priority: p, order, version });
        out.push("OK");
      }
      break;
    }
    case "RUN": {
      const top = cleanTop();
      if (top === undefined) {
        out.push("IDLE");
      } else {
        heap2.pop();
        waiting2.delete(top.name);
        out.push(top.name);
      }
      break;
    }
    case "PEEK": {
      const top = cleanTop();
      if (top === undefined) {
        out.push("IDLE");
      } else {
        out.push(top.name);
      }
      break;
    }
    case "BOOST": {
      const name = parts[1];
      const d = Number(parts[2]);
      const state = waiting2.get(name);
      if (state === undefined) {
        out.push("ERR");
      } else {
        const newPriority = state.priority + d;
        const version = ++versionCounter;
        const order = nextOrder2++;
        waiting2.set(name, { priority: newPriority, order, version });
        heap2.push({ name, priority: newPriority, order, version });
        out.push("OK");
      }
      break;
    }
    case "COUNT": {
      out.push(String(waiting2.size));
      break;
    }
    default:
      break;
  }
});

rl.on("close", () => {
  process.stdout.write(out.join("\n") + (out.length > 0 ? "\n" : ""));
  process.exit(0);
});

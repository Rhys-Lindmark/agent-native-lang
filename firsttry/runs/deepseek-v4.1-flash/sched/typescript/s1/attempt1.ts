import * as readline from "node:readline";

// A waiting task entry. Priorities can exceed 32-bit range, so use bigint.
// We maintain a "sequence" number representing eligibility order. Higher priority wins;
// among equal priority, smaller sequence (earlier eligible) wins. BOOST assigns a new
// sequence larger than any previously assigned sequence, making it eligible "now" (after
// every task already waiting for tie-breaking purposes).

interface Task {
  name: string;
  priority: bigint;
  seq: number;
}

// Max-heap ordered by (priority desc, seq asc).
class Heap {
  private data: Task[] = [];

  private less(a: Task, b: Task): boolean {
    // returns true if a should come before b (a has higher scheduling priority)
    if (a.priority !== b.priority) return a.priority > b.priority;
    return a.seq < b.seq;
  }

  size(): number {
    return this.data.length;
  }

  peek(): Task | undefined {
    return this.data[0];
  }

  push(t: Task): void {
    const d = this.data;
    d.push(t);
    let i = d.length - 1;
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (this.less(d[i], d[parent])) {
        const tmp = d[i];
        d[i] = d[parent];
        d[parent] = tmp;
        i = parent;
      } else {
        break;
      }
    }
  }

  pop(): Task | undefined {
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
        if (l < n && this.less(d[l], d[best])) best = l;
        if (r < n && this.less(d[r], d[best])) best = r;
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

const waiting = new Map<string, Task>();
const heap = new Heap();
let seqCounter = 0;

// Note: BOOST must remove and reinsert the task into the heap with a new seq.
// Since we don't have decrease-key, we need to remove the old heap entry.
// To handle removal efficiently, we use lazy deletion: mark tasks as stale via a
// version/validity flag and skip them when popping. But PEEK/RUN need valid tops.
// Simpler: on BOOST, we mark the old Task object as invalid (removed from map),
// create a new Task object with new priority and seq, insert into map and heap.
// Stale entries in heap are skipped when popped.

interface HeapEntry extends Task {
  valid: boolean;
}

// Redefine heap to use HeapEntry with validity.
class Heap2 {
  private data: HeapEntry[] = [];

  private less(a: HeapEntry, b: HeapEntry): boolean {
    if (a.priority !== b.priority) return a.priority > b.priority;
    return a.seq < b.seq;
  }

  size(): number {
    return this.data.length;
  }

  private cleanTop(): void {
    while (this.data.length > 0 && !this.data[0].valid) {
      // pop invalid
      this.popRaw();
    }
  }

  private popRaw(): HeapEntry | undefined {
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
        if (l < n && this.less(d[l], d[best])) best = l;
        if (r < n && this.less(d[r], d[best])) best = r;
        if (best === i) break;
        const tmp = d[i];
        d[i] = d[best];
        d[best] = tmp;
        i = best;
      }
    }
    return top;
  }

  peek(): HeapEntry | undefined {
    this.cleanTop();
    return this.data[0];
  }

  push(t: HeapEntry): void {
    const d = this.data;
    d.push(t);
    let i = d.length - 1;
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (this.less(d[i], d[parent])) {
        const tmp = d[i];
        d[i] = d[parent];
        d[parent] = tmp;
        i = parent;
      } else {
        break;
      }
    }
  }

  pop(): HeapEntry | undefined {
    this.cleanTop();
    if (this.data.length === 0) return undefined;
    return this.popRaw();
  }
}

const heap2 = new Heap2();

function processLine(line: string): string {
  const parts = line.split(" ");
  const cmd = parts[0];
  switch (cmd) {
    case "ADD": {
      const name = parts[1];
      const p = BigInt(parts[2]);
      if (waiting.has(name)) return "ERR";
      const entry: HeapEntry = {
        name,
        priority: p,
        seq: seqCounter++,
        valid: true,
      };
      waiting.set(name, entry);
      heap2.push(entry);
      return "OK";
    }
    case "RUN": {
      const top = heap2.pop();
      if (!top) return "IDLE";
      waiting.delete(top.name);
      return top.name;
    }
    case "PEEK": {
      const top = heap2.peek();
      if (!top) return "IDLE";
      return top.name;
    }
    case "BOOST": {
      const name = parts[1];
      const d = BigInt(parts[2]);
      const old = waiting.get(name);
      if (!old) return "ERR";
      // Invalidate old entry.
      (old as HeapEntry).valid = false;
      const entry: HeapEntry = {
        name,
        priority: old.priority + d,
        seq: seqCounter++,
        valid: true,
      };
      waiting.set(name, entry);
      heap2.push(entry);
      return "OK";
    }
    case "COUNT": {
      return String(waiting.size);
    }
    default:
      return "ERR";
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

const out: string[] = [];
rl.on("line", (line: string) => {
  if (line.length === 0) return;
  out.push(processLine(line));
});

rl.on("close", () => {
  process.stdout.write(out.join("\n") + (out.length > 0 ? "\n" : ""));
});

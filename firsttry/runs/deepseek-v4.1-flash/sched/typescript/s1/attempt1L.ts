import * as readline from "node:readline";

interface HeapEntry {
  name: string;
  priority: bigint;
  seq: number;
  valid: boolean;
}

class Heap {
  private data: HeapEntry[] = [];

  private less(a: HeapEntry, b: HeapEntry): boolean {
    if (a.priority !== b.priority) return a.priority > b.priority;
    return a.seq < b.seq;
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

  private cleanTop(): void {
    while (this.data.length > 0 && !this.data[0].valid) {
      this.popRaw();
    }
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

const waiting = new Map<string, HeapEntry>();
const heap = new Heap();
let seqCounter = 0;

function processLine(line: string): string {
  const parts = line.split(" ");
  const cmd = parts[0];
  switch (cmd) {
    case "ADD": {
      const name = parts[1];
      const p = BigInt(parts[2]);
      if (waiting.has(name)) return "ERR";
      const entry: HeapEntry = { name, priority: p, seq: seqCounter++, valid: true };
      waiting.set(name, entry);
      heap.push(entry);
      return "OK";
    }
    case "RUN": {
      const top = heap.pop();
      if (!top) return "IDLE";
      waiting.delete(top.name);
      return top.name;
    }
    case "PEEK": {
      const top = heap.peek();
      if (!top) return "IDLE";
      return top.name;
    }
    case "BOOST": {
      const name = parts[1];
      const d = BigInt(parts[2]);
      const old = waiting.get(name);
      if (!old) return "ERR";
      old.valid = false;
      const entry: HeapEntry = {
        name,
        priority: old.priority + d,
        seq: seqCounter++,
        valid: true,
      };
      waiting.set(name, entry);
      heap.push(entry);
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

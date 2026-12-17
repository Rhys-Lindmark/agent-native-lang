import * as readline from "node:readline";

class LRUCache {
  private capacity: number;
  private map: Map<string, string>;

  constructor(capacity: number) {
    this.capacity = capacity;
    this.map = new Map();
  }

  get(key: string): string {
    if (!this.map.has(key)) return "-1";
    const value = this.map.get(key)!;
    this.map.delete(key);
    this.map.set(key, value);
    return value;
  }

  put(key: string, value: string): void {
    if (this.capacity === 0) return;
    if (this.map.has(key)) {
      this.map.delete(key);
    }
    this.map.set(key, value);
    if (this.map.size > this.capacity) {
      const oldest = this.map.keys().next().value;
      if (oldest !== undefined) this.map.delete(oldest);
    }
  }
}

function main(): void {
  const rl = readline.createInterface({ input: process.stdin });
  let capacity: number | null = null;
  let cache: LRUCache | null = null;
  const out: string[] = [];

  rl.on("line", (line: string) => {
    if (capacity === null) {
      const trimmed = line.trim();
      const c = parseInt(trimmed, 10);
      if (isNaN(c) || c < 0) {
        out.push("ERR");
        cache = new LRUCache(0);
        capacity = 0;
        return;
      }
      capacity = c;
      cache = new LRUCache(c);
      return;
    }
    if (cache === null) return;
    const trimmed = line.trim();
    if (trimmed === "") return;
    const parts = trimmed.split(/\s+/);
    const cmd = parts[0];
    if (cmd === "GET") {
      if (parts.length !== 2) {
        out.push("ERR");
        return;
      }
      out.push(cache.get(parts[1]));
    } else if (cmd === "PUT") {
      if (parts.length !== 3) {
        out.push("ERR");
        return;
      }
      cache.put(parts[1], parts[2]);
    } else {
      out.push("ERR");
    }
  });

  rl.on("close", () => {
    process.stdout.write(out.length > 0 ? out.join("\n") + "\n" : "");
    process.exit(0);
  });
}

main();

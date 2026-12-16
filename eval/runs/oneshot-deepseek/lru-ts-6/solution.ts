// LRU cache simulator
// Reads capacity and commands from stdin, writes GET results to stdout.

class LRUCache {
  private capacity: number;
  private map: Map<string, string>;

  constructor(capacity: number) {
    this.capacity = capacity;
    this.map = new Map();
  }

  get(key: string): string | undefined {
    if (!this.map.has(key)) return undefined;
    const value = this.map.get(key)!;
    // Move to most recently used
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
      // Evict least recently used (first key in insertion order)
      const lruKey = this.map.keys().next().value;
      if (lruKey !== undefined) {
        this.map.delete(lruKey);
      }
    }
  }
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(1 << 16);
  let input = "";

  // Read all of stdin
  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) break;
    input += decoder.decode(buffer.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const lines = input.split("\n");
  let idx = 0;

  // Skip possible leading empty lines? First line is capacity.
  // Trim trailing '\r' for CRLF inputs.
  const firstLine = (lines[0] ?? "").replace(/\r$/, "").trim();
  if (firstLine === "") {
    return;
  }
  const capacity = parseInt(firstLine, 10);
  const cache = new LRUCache(capacity);

  const out: string[] = [];

  for (let i = 1; i < lines.length; i++) {
    const rawLine = lines[i].replace(/\r$/, "");
    const line = rawLine.trim();
    if (line === "") continue;

    const parts = line.split(/\s+/);
    const cmd = parts[0];

    if (cmd === "GET") {
      const key = parts[1];
      const val = cache.get(key);
      out.push(val === undefined ? "-1" : val);
    } else if (cmd === "PUT") {
      const key = parts[1];
      const value = parts[2];
      cache.put(key, value);
    }
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

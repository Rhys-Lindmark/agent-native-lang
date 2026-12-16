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
      // Evict least recently used (first inserted in Map iteration order)
      const oldest = this.map.keys().next().value as string;
      this.map.delete(oldest);
    }
  }
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const lines = input.split("\n");
  const outParts: string[] = [];
  if (lines.length === 0) {
    await Deno.stdout.write(new TextEncoder().encode(outParts.join("")));
    return;
  }

  const first = lines[0].trim();
  const capacity = parseInt(first, 10);
  const cache = new LRUCache(Number.isNaN(capacity) ? 0 : capacity);

  for (let i = 1; i < lines.length; i++) {
    const line = lines[i].trim();
    if (line === "") continue;
    const parts = line.split(/\s+/);
    const cmd = parts[0];
    if (cmd === "GET") {
      const key = parts[1];
      outParts.push(cache.get(key) + "\n");
    } else if (cmd === "PUT") {
      const key = parts[1];
      const value = parts[2];
      cache.put(key, value);
    }
  }

  await Deno.stdout.write(new TextEncoder().encode(outParts.join("")));
}

if (import.meta.main) {
  await main();
}

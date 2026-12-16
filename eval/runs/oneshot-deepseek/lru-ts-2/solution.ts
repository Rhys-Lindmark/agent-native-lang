// LRU cache simulation
// Reads capacity and commands from stdin, writes results to stdout.

const decoder = new TextDecoder();

// Read all of stdin synchronously using a loop over Deno.stdin.readSync.
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(65536);
while (true) {
  const n = Deno.stdin.readSync(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
  if (n < buf.length) break;
}

let total = 0;
for (const c of chunks) total += c.length;
const all = new Uint8Array(total);
let off = 0;
for (const c of chunks) {
  all.set(c, off);
  off += c.length;
}

const input = decoder.decode(all);
const lines = input.split("\n");

let idx = 0;
while (idx < lines.length && lines[idx]!.trim() === "") idx++;

if (idx >= lines.length) {
  Deno.exit(0);
}

const capacity = Number(lines[idx++]!.trim());

// LRU cache using a Map (insertion order = recency order).
const cache = new Map<string, string>();

const out: string[] = [];

for (; idx < lines.length; idx++) {
  const line = lines[idx]!.trim();
  if (line === "") continue;
  const parts = line.split(/\s+/);
  const cmd = parts[0];

  if (cmd === "GET") {
    const k = parts[1]!;
    if (cache.has(k)) {
      const v = cache.get(k)!;
      cache.delete(k);
      cache.set(k, v);
      out.push(v);
    } else {
      out.push("-1");
    }
  } else if (cmd === "PUT") {
    const k = parts[1]!;
    const v = parts[2]!;
    if (capacity === 0) {
      continue;
    }
    if (cache.has(k)) {
      cache.delete(k);
    }
    cache.set(k, v);
    if (cache.size > capacity) {
      const firstKey = cache.keys().next().value as string;
      cache.delete(firstKey);
    }
  }
}

if (out.length > 0) {
  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}

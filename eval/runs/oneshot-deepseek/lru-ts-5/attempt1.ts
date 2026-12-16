// LRU cache simulator
// Reads capacity from first line, then GET/PUT commands.
// Writes GET results to stdout.

const decoder = new TextDecoder();
const encoder = new TextEncoder();

// Read all of stdin
const buf = new Uint8Array(65536);
let input = "";
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  input += decoder.decode(buf.subarray(0, n));
}

const lines = input.split("\n");

// Parse capacity
const capacity = parseInt(lines[0].trim(), 10);

// LRU cache using a Map (insertion order = recency order, oldest first)
// We'll maintain: on access/insert, delete then re-set to move to end (most recent).
const cache = new Map<string, string>();

const out: string[] = [];

for (let i = 1; i < lines.length; i++) {
  const line = lines[i].trim();
  if (line === "") continue;
  const parts = line.split(/\s+/);
  const cmd = parts[0];

  if (cmd === "GET") {
    const k = parts[1];
    if (cache.has(k)) {
      const v = cache.get(k)!;
      // Move to most recently used
      cache.delete(k);
      cache.set(k, v);
      out.push(v);
    } else {
      out.push("-1");
    }
  } else if (cmd === "PUT") {
    const k = parts[1];
    const v = parts[2];
    if (capacity === 0) {
      // Nothing stored
      continue;
    }
    // Remove existing so re-set moves to end
    cache.delete(k);
    cache.set(k, v);
    // Evict if over capacity
    while (cache.size > capacity) {
      const oldest = cache.keys().next().value;
      if (oldest === undefined) break;
      cache.delete(oldest);
    }
  }
}

if (out.length > 0) {
  await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
}

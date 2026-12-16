// LRU cache simulation
// Reads capacity and commands from stdin, writes results to stdout.

const decoder = new TextDecoder();
const input = decoder.decode(Deno.readAllSync(Deno.stdin));
const lines = input.split("\n");

let idx = 0;
// Skip possible leading empty lines? No — first line is capacity.
// But handle trailing newline gracefully.
while (idx < lines.length && lines[idx].trim() === "") idx++;

if (idx >= lines.length) {
  Deno.exit(0);
}

const capLine = lines[idx++]!.trim();
const capacity = Number(capLine);

// LRU cache using a Map (insertion order = recency order).
// On access, delete and re-insert to move to "most recent" end.
// Eviction = delete first key.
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
      // Move to most recent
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
      // Nothing stored
      continue;
    }
    if (cache.has(k)) {
      cache.delete(k);
    }
    cache.set(k, v);
    if (cache.size > capacity) {
      // Evict least recently used = first key
      const firstKey = cache.keys().next().value as string;
      cache.delete(firstKey);
    }
  }
}

if (out.length > 0) {
  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}

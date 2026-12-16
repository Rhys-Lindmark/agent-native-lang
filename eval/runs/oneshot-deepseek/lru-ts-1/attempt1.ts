// LRU cache simulator
// Reads capacity and operations from stdin, writes GET results to stdout.

const decoder = new TextDecoder();
const raw = decoder.decode(await Deno.readAll(Deno.stdin));

// Split into lines, handling both \n and \r\n
const lines = raw.split(/\r?\n/);

let idx = 0;
// Skip leading empty lines? The first line is capacity, so take first non-empty.
// But spec says first line is capacity; still, be robust.
while (idx < lines.length && lines[idx].trim() === "") idx++;

if (idx >= lines.length) {
  // No input
  Deno.exit(0);
}

const capLine = lines[idx++].trim();
const capacity = Number(capLine);

// Validate capacity is a number (defensive)
const C = Number.isFinite(capacity) ? Math.max(0, Math.floor(capacity)) : 0;

// Map from key -> value
const map = new Map<string, string>();

// Doubly linked list for LRU ordering using Map insertion order? 
// Map preserves insertion order, but we need move-to-front on access.
// We'll implement with a Map plus manual ordering via a doubly linked list
// to guarantee O(1) operations. For simplicity and correctness with up to 100k ops,
// we can use Map's insertion order trick: delete and re-set to move to end (MRU),
// and evict from the beginning (LRU). Map iteration order is insertion order,
// and delete+set moves key to the end. This is O(1) amortized.

const out: string[] = [];

for (; idx < lines.length; idx++) {
  const line = lines[idx];
  if (line === undefined) break;
  const trimmed = line.trim();
  if (trimmed === "") continue;

  const parts = trimmed.split(/\s+/);
  const op = parts[0];

  if (op === "GET") {
    const k = parts[1];
    if (k === undefined) continue;
    if (C === 0) {
      out.push("-1");
      continue;
    }
    if (map.has(k)) {
      const v = map.get(k)!;
      // Move to MRU: delete and re-insert
      map.delete(k);
      map.set(k, v);
      out.push(v);
    } else {
      out.push("-1");
    }
  } else if (op === "PUT") {
    const k = parts[1];
    const v = parts[2];
    if (k === undefined || v === undefined) continue;
    if (C === 0) {
      // nothing stored
      continue;
    }
    if (map.has(k)) {
      map.delete(k);
      map.set(k, v);
    } else {
      map.set(k, v);
      if (map.size > C) {
        // Evict LRU: first key in iteration order
        const lruKey = map.keys().next().value;
        if (lruKey !== undefined) {
          map.delete(lruKey);
        }
      }
    }
  }
  // Unknown ops ignored
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

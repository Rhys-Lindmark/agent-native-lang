// LRU cache simulator
// Reads all of stdin, processes commands, writes output to stdout.

async function main(): Promise<void> {
  // Read all of stdin as text
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }

  // Concatenate
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const all = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  const text = new TextDecoder().decode(all);

  // Split into lines
  const lines = text.split("\n");
  // Remove trailing empty line(s) but keep structure
  // We'll iterate with index
  let idx = 0;

  // Skip leading empty lines? The first line is capacity. Assume well-formed.
  // Find first non-empty line for capacity
  while (idx < lines.length && lines[idx].trim() === "") idx++;
  if (idx >= lines.length) {
    // No input
    return;
  }

  const capacity = parseInt(lines[idx].trim(), 10);
  idx++;

  // LRU cache implementation using Map (insertion order = LRU to MRU)
  // We'll use a Map<string, string>. On access, delete and re-insert to move to end.
  const cache = new Map<string, string>();

  const outParts: string[] = [];

  for (; idx < lines.length; idx++) {
    const line = lines[idx];
    if (line.length === 0) continue;
    // Trim trailing \r if present
    let s = line;
    if (s.endsWith("\r")) s = s.slice(0, -1);
    if (s.trim() === "") continue;

    // Parse command
    // Format: "GET k" or "PUT k v"
    // Tokens separated by spaces
    // We can split by space
    const parts = s.split(" ");
    // Filter out possible empty tokens from multiple spaces? Task says tokens without spaces, so single spaces.
    // But be safe: filter empty
    const tokens: string[] = [];
    for (const p of parts) {
      if (p.length > 0) tokens.push(p);
    }
    if (tokens.length === 0) continue;

    const cmd = tokens[0];

    if (cmd === "GET") {
      if (tokens.length < 2) continue; // malformed, skip
      const k = tokens[1];
      const v = cache.get(k);
      if (v === undefined) {
        outParts.push("-1\n");
      } else {
        outParts.push(v + "\n");
        // Move to MRU: delete and re-insert
        cache.delete(k);
        cache.set(k, v);
      }
    } else if (cmd === "PUT") {
      if (tokens.length < 3) continue; // malformed
      const k = tokens[1];
      const v = tokens[2];
      if (capacity === 0) {
        // Nothing stored
        continue;
      }
      // If key exists, delete first to update position
      if (cache.has(k)) {
        cache.delete(k);
      }
      cache.set(k, v);
      // Evict if over capacity
      if (cache.size > capacity) {
        // Least recently used is the first key in Map iteration order
        const lruKey = cache.keys().next().value;
        if (lruKey !== undefined) {
          cache.delete(lruKey);
        }
      }
    } else {
      // Unknown command, ignore
    }
  }

  // Write output
  if (outParts.length > 0) {
    const output = outParts.join("");
    const encoder = new TextEncoder();
    const data = encoder.encode(output);
    let written = 0;
    while (written < data.length) {
      const n = await Deno.stdout.write(data.subarray(written));
      written += n;
    }
  }
}

await main();

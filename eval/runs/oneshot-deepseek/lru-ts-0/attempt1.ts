async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const raw = await new Response(Deno.stdin.readable).text();

  const lines = raw.split("\n");
  let idx = 0;

  // Read capacity (first non-empty line)
  while (idx < lines.length && lines[idx].trim() === "") idx++;
  if (idx >= lines.length) return;
  const capacity = parseInt(lines[idx].trim(), 10);
  idx++;

  // LRU cache using Map (insertion order = recency order; oldest first)
  const cache = new Map<string, string>();
  const out: string[] = [];

  for (; idx < lines.length; idx++) {
    const line = lines[idx].trim();
    if (line === "") continue;

    const parts = line.split(/\s+/);
    const op = parts[0];

    if (op === "GET") {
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
    } else if (op === "PUT") {
      const k = parts[1];
      const v = parts[2];
      if (capacity === 0) continue;
      if (cache.has(k)) {
        cache.delete(k);
      }
      cache.set(k, v);
      if (cache.size > capacity) {
        // Evict least recently used (first inserted)
        const oldest = cache.keys().next().value as string;
        cache.delete(oldest);
      }
    }
  }

  if (out.length > 0) {
    Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

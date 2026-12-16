async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(65536);
  let pending = "";
  let capacity: number | null = null;
  const cache = new Map<string, string>();
  const out: string[] = [];

  const processLine = (line: string): void => {
    if (line.length === 0) return;
    if (capacity === null) {
      capacity = Number(line.trim());
      return;
    }
    const parts = line.trim().split(/\s+/);
    const cmd = parts[0];
    if (cmd === "GET") {
      const k = parts[1]!;
      const v = cache.get(k);
      if (v === undefined) {
        out.push("-1");
      } else {
        out.push(v);
        // move to most recently used
        cache.delete(k);
        cache.set(k, v);
      }
    } else if (cmd === "PUT") {
      const k = parts[1]!;
      const v = parts[2]!;
      if (capacity === 0) return;
      if (cache.has(k)) {
        cache.delete(k);
      } else if (cache.size >= capacity) {
        // evict LRU: first key in insertion order
        const firstKey = cache.keys().next().value as string;
        cache.delete(firstKey);
      }
      cache.set(k, v);
    }
  };

  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) {
      if (pending.length > 0) processLine(pending);
      break;
    }
    pending += decoder.decode(buffer.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) !== -1) {
      const line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      processLine(line);
    }
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

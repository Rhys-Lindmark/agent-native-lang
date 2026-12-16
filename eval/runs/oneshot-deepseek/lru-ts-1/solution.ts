// LRU cache simulator
// Reads capacity and operations from stdin, writes GET results to stdout.

const decoder = new TextDecoder();
const raw = decoder.decode(await readAll(Deno.stdin));

async function readAll(r: Deno.Reader): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await r.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const result = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    result.set(c, off);
    off += c.length;
  }
  return result;
}

const lines = raw.split(/\r?\n/);

let idx = 0;
while (idx < lines.length && lines[idx].trim() === "") idx++;

if (idx >= lines.length) {
  Deno.exit(0);
}

const capLine = lines[idx++].trim();
const capacity = Number(capLine);
const C = Number.isFinite(capacity) ? Math.max(0, Math.floor(capacity)) : 0;

const map = new Map<string, string>();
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
      continue;
    }
    if (map.has(k)) {
      map.delete(k);
      map.set(k, v);
    } else {
      map.set(k, v);
      if (map.size > C) {
        const lruKey = map.keys().next().value;
        if (lruKey !== undefined) {
          map.delete(lruKey);
        }
      }
    }
  }
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

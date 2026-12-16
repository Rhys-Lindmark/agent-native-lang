// LRU cache simulation
// Reads from stdin, writes to stdout.

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();

  // Read all of stdin
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(1 << 16);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    // Copy the used portion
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
  const text = decoder.decode(all);

  // Parse lines
  const lines = text.split("\n");
  // Remove trailing empty from final newline
  // We'll iterate with an index; skip empty lines at end.

  let lineIdx = 0;
  // Skip leading empty lines? First line should be capacity.
  // Find first non-empty line for capacity.
  while (lineIdx < lines.length && lines[lineIdx].trim() === "") lineIdx++;
  if (lineIdx >= lines.length) {
    // No input
    return;
  }
  const capStr = lines[lineIdx].trim();
  lineIdx++;
  const capacity = parseInt(capStr, 10);
  if (Number.isNaN(capacity)) {
    // Invalid; treat as 0? Spec says valid input.
    return;
  }

  // LRU cache implementation with doubly linked list + map
  // We'll use plain objects and arrays for node storage.
  // Node: { key: string, value: string, prev: number, next: number }
  // Use arrays: keys[], values[], prev[], next[] with indices.
  // Head = most recently used, Tail = least recently used.
  // Use -1 for null.

  const keyArr: string[] = [];
  const valArr: string[] = [];
  const prevArr: number[] = [];
  const nextArr: number[] = [];
  const map = new Map<string, number>();

  let head = -1;
  let tail = -1;

  const outParts: string[] = [];

  function unlink(idx: number): void {
    const p = prevArr[idx];
    const n = nextArr[idx];
    if (p !== -1) {
      nextArr[p] = n;
    } else {
      head = n;
    }
    if (n !== -1) {
      prevArr[n] = p;
    } else {
      tail = p;
    }
    prevArr[idx] = -1;
    nextArr[idx] = -1;
  }

  function pushFront(idx: number): void {
    prevArr[idx] = -1;
    nextArr[idx] = head;
    if (head !== -1) {
      prevArr[head] = idx;
    }
    head = idx;
    if (tail === -1) {
      tail = idx;
    }
  }

  function removeTail(): number {
    const t = tail;
    if (t === -1) return -1;
    unlink(t);
    return t;
  }

  function moveToFront(idx: number): void {
    if (head === idx) return;
    unlink(idx);
    pushFront(idx);
  }

  for (; lineIdx < lines.length; lineIdx++) {
    const raw = lines[lineIdx];
    // Trim trailing \r
    let line = raw;
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.trim() === "") continue;
    // Parse
    // Format: "GET k" or "PUT k v"
    // Split by spaces
    const parts = line.split(" ");
    // Filter empty parts? Tokens have no spaces; split by single space should be fine.
    // But there could be multiple spaces? Spec says tokens without spaces, format is "GET k" or "PUT k v".
    // We'll filter out empty strings to be safe.
    const toks: string[] = [];
    for (const p of parts) {
      if (p !== "") toks.push(p);
    }
    if (toks.length === 0) continue;
    const cmd = toks[0];
    if (cmd === "GET") {
      if (toks.length < 2) continue;
      const k = toks[1];
      const idx = map.get(k);
      if (idx === undefined) {
        outParts.push("-1");
      } else {
        outParts.push(valArr[idx]);
        moveToFront(idx);
      }
    } else if (cmd === "PUT") {
      if (toks.length < 3) continue;
      const k = toks[1];
      const v = toks[2];
      if (capacity === 0) {
        // Nothing stored
        continue;
      }
      const existing = map.get(k);
      if (existing !== undefined) {
        valArr[existing] = v;
        moveToFront(existing);
      } else {
        // Insert new
        const idx = keyArr.length;
        keyArr.push(k);
        valArr.push(v);
        prevArr.push(-1);
        nextArr.push(-1);
        map.set(k, idx);
        pushFront(idx);
        if (map.size > capacity) {
          const t = removeTail();
          if (t !== -1) {
            map.delete(keyArr[t]);
            // We don't reuse slots; that's fine.
          }
        }
      }
    }
  }

  if (outParts.length > 0) {
    const out = outParts.join("\n") + "\n";
    await Deno.stdout.write(encoder.encode(out));
  }
}

main();

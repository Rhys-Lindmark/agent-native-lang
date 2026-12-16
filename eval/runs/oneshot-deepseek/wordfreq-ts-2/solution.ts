async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  const text = decoder.decode(all);

  // Parse first line as k
  let idx = 0;
  // skip nothing; first line is k
  while (idx < text.length && text[idx] !== "\n" && text[idx] !== "\r") idx++;
  const kStr = text.slice(0, idx).trim();
  const k = kStr === "" ? 0 : parseInt(kStr, 10);
  // Skip past the newline (handle \r\n)
  if (idx < text.length) {
    if (text[idx] === "\r" && idx + 1 < text.length && text[idx + 1] === "\n") {
      idx += 2;
    } else {
      idx += 1;
    }
  }

  const counts = new Map<string, number>();
  let wordStart = -1;
  const isWordChar = (code: number): boolean =>
    (code >= 97 && code <= 122) || (code >= 48 && code <= 57);
  const toLower = (code: number): number =>
    code >= 65 && code <= 90 ? code + 32 : code;

  for (let i = idx; i <= text.length; i++) {
    let code = -1;
    if (i < text.length) {
      code = text.charCodeAt(i);
    }
    if (i < text.length && isWordChar(toLower(code))) {
      if (wordStart === -1) wordStart = i;
    } else {
      if (wordStart !== -1) {
        // build word lowercased
        let w = "";
        for (let j = wordStart; j < i; j++) {
          w += String.fromCharCode(toLower(text.charCodeAt(j)));
        }
        counts.set(w, (counts.get(w) ?? 0) + 1);
        wordStart = -1;
      }
    }
  }

  const entries: [string, number][] = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    // ascending byte order
    const ab = new TextEncoder().encode(a[0]);
    const bb = new TextEncoder().encode(b[0]);
    const len = Math.min(ab.length, bb.length);
    for (let i = 0; i < len; i++) {
      if (ab[i] !== bb[i]) return ab[i] - bb[i];
    }
    return ab.length - bb.length;
  });

  const out: string[] = [];
  const limit = Math.min(k, entries.length);
  for (let i = 0; i < limit; i++) {
    out.push(`${entries[i][0]} ${entries[i][1]}`);
  }
  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

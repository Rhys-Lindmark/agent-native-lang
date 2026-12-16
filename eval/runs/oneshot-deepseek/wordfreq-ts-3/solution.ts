async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  for await (const chunk of Deno.stdin.readable) {
    chunks.push(chunk);
  }
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const buf = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    buf.set(c, off);
    off += c.length;
  }
  const text = decoder.decode(buf);

  // Find first newline to separate k from the rest.
  let nl = text.indexOf("\n");
  let kLine: string;
  let rest: string;
  if (nl === -1) {
    kLine = text;
    rest = "";
  } else {
    kLine = text.slice(0, nl);
    rest = text.slice(nl + 1);
  }
  const k = parseInt(kLine.trim(), 10);
  if (isNaN(k) || k <= 0) {
    return;
  }

  const counts = new Map<string, number>();
  let i = 0;
  const n = rest.length;
  while (i < n) {
    // skip non-word chars
    while (i < n) {
      const c = rest.charCodeAt(i);
      if ((c >= 97 && c <= 122) || (c >= 48 && c <= 57) || (c >= 65 && c <= 90)) break;
      i++;
    }
    if (i >= n) break;
    const start = i;
    while (i < n) {
      const c = rest.charCodeAt(i);
      if ((c >= 97 && c <= 122) || (c >= 48 && c <= 57) || (c >= 65 && c <= 90)) {
        i++;
      } else {
        break;
      }
    }
    let word = rest.slice(start, i);
    // lowercase ASCII A-Z
    let needsLower = false;
    for (let j = 0; j < word.length; j++) {
      const c = word.charCodeAt(j);
      if (c >= 65 && c <= 90) { needsLower = true; break; }
    }
    if (needsLower) {
      let lowered = "";
      for (let j = 0; j < word.length; j++) {
        const c = word.charCodeAt(j);
        if (c >= 65 && c <= 90) {
          lowered += String.fromCharCode(c + 32);
        } else {
          lowered += word[j];
        }
      }
      word = lowered;
    }
    counts.set(word, (counts.get(word) ?? 0) + 1);
  }

  const entries: [string, number][] = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    // ascending byte order
    if (a[0] < b[0]) return -1;
    if (a[0] > b[0]) return 1;
    return 0;
  });

  const limit = Math.min(k, entries.length);
  const out: string[] = [];
  for (let j = 0; j < limit; j++) {
    out.push(`${entries[j][0]} ${entries[j][1]}`);
  }
  if (out.length > 0) {
    const encoder = new TextEncoder();
    await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
  }
}

await main();

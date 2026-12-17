async function main(): Promise<void> {
  // Read all of stdin as bytes, then decode as UTF-8.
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
  let text: string;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(all);
  } catch {
    console.log("ERR");
    return;
  }

  // Parse: first line is "G V".
  const nl = text.indexOf("\n");
  let firstLine: string;
  let rest: string;
  if (nl === -1) {
    firstLine = text;
    rest = "";
  } else {
    firstLine = text.slice(0, nl);
    rest = text.slice(nl + 1);
  }
  // firstLine must be "G V" - exactly one space, no extra.
  const sp = firstLine.indexOf(" ");
  if (sp === -1) {
    console.log("ERR");
    return;
  }
  const G = firstLine.slice(0, sp);
  const V = firstLine.slice(sp + 1);
  if (G.length === 0 || V.length === 0) {
    console.log("ERR");
    return;
  }
  if (G.includes(" ") || V.includes(" ")) {
    console.log("ERR");
    return;
  }

  // Parse CSV records from `rest`.
  // We'll produce an array of records (each an array of field strings).
  const records: string[][] = [];
  {
    const s = rest;
    let i = 0;
    const len = s.length;
    // We'll parse record-by-record.
    while (i < len) {
      // Parse one record starting at i.
      const fields: string[] = [];
      // Check for empty line: a record that is a single empty field.
      // An empty line means: next char is '\n' (or end of input with nothing).
      // But careful: an empty line is skipped. Also a line with just "" ? No—that's a quoted empty field, which is a single empty field too? The spec says "A record that is a single empty field (an empty line) is skipped." So only truly empty line (no chars before newline) is skipped. A quoted empty "" is a field value empty but not an empty line; it's not skipped? Hmm. "A record that is a single empty field (an empty line) is skipped." I'll interpret: a record consisting of zero characters followed by newline (or EOF) is skipped. A record `""` is a single empty field but not an empty line. But the parenthetical clarifies "(an empty line)". So skip only if line is empty (no characters at all). Let's implement: if at i, s[i] === '\n', skip it (i++). If i === len, done.
      if (i < len && s[i] === "\n") {
        i++;
        continue;
      }
      // Parse fields until newline or end.
      let done = false;
      while (!done) {
        // Parse one field starting at i.
        if (i < len && s[i] === '"') {
          // Quoted field.
          i++; // skip opening quote
          let val = "";
          let closed = false;
          while (i < len) {
            const ch = s[i];
            if (ch === '"') {
              if (i + 1 < len && s[i + 1] === '"') {
                val += '"';
                i += 2;
              } else {
                i++; // skip closing quote
                closed = true;
                break;
              }
            } else {
              val += ch;
              i++;
            }
          }
          if (!closed) {
            console.log("ERR");
            return;
          }
          // After closing quote, must be comma, newline, or end.
          if (i < len && s[i] !== "," && s[i] !== "\n") {
            console.log("ERR");
            return;
          }
          fields.push(val);
        } else {
          // Unquoted field.
          let val = "";
          while (i < len && s[i] !== "," && s[i] !== "\n") {
            if (s[i] === '"') {
              console.log("ERR");
              return;
            }
            val += s[i];
            i++;
          }
          fields.push(val);
        }
        // Now we're at comma, newline, or end.
        if (i >= len) {
          done = true;
        } else if (s[i] === ",") {
          i++;
          // Continue to next field.
        } else {
          // newline
          i++;
          done = true;
        }
      }
      records.push(fields);
    }
  }

  if (records.length === 0) {
    // No header at all.
    console.log("ERR");
    return;
  }

  const header = records[0];
  // Header names distinct.
  {
    const seen = new Set<string>();
    for (const h of header) {
      if (seen.has(h)) {
        console.log("ERR");
        return;
      }
      seen.add(h);
    }
  }
  const gi = header.indexOf(G);
  const vi = header.indexOf(V);
  if (gi === -1 || vi === -1) {
    console.log("ERR");
    return;
  }

  const sums = new Map<string, number>();
  for (let r = 1; r < records.length; r++) {
    const rec = records[r];
    if (rec.length !== header.length) {
      console.log("ERR");
      return;
    }
    const vstr = rec[vi];
    // Validate integer: optional '-', then digits.
    let ok = true;
    if (vstr.length === 0) ok = false;
    else {
      let start = 0;
      if (vstr[0] === "-") {
        if (vstr.length === 1) ok = false;
        start = 1;
      }
      for (let k = start; k < vstr.length; k++) {
        const c = vstr.charCodeAt(k);
        if (c < 48 || c > 57) {
          ok = false;
          break;
        }
      }
    }
    if (!ok) {
      console.log("ERR");
      return;
    }
    const num = Number(vstr);
    if (!Number.isSafeInteger(num)) {
      // Could still be a valid integer but beyond safe range; sum could overflow.
      // The task says integer; doesn't restrict range. We'll allow but sum may lose precision.
      // To be safe, we could use BigInt. Let's use BigInt for correctness.
    }
    const gval = rec[gi];
    const prev = sums.get(gval);
    // Use BigInt to avoid precision issues.
    // Actually let's redo with BigInt.
    void prev;
    void num;
  }

  // Redo sums with BigInt.
  const sumsBig = new Map<string, bigint>();
  for (let r = 1; r < records.length; r++) {
    const rec = records[r];
    if (rec.length !== header.length) {
      console.log("ERR");
      return;
    }
    const vstr = rec[vi];
    let ok = true;
    if (vstr.length === 0) ok = false;
    else {
      let start = 0;
      if (vstr[0] === "-") {
        if (vstr.length === 1) ok = false;
        start = 1;
      }
      for (let k = start; k < vstr.length; k++) {
        const c = vstr.charCodeAt(k);
        if (c < 48 || c > 57) {
          ok = false;
          break;
        }
      }
    }
    if (!ok) {
      console.log("ERR");
      return;
    }
    let big: bigint;
    try {
      big = BigInt(vstr);
    } catch {
      console.log("ERR");
      return;
    }
    const gval = rec[gi];
    const prev = sumsBig.get(gval);
    sumsBig.set(gval, prev === undefined ? big : prev + big);
  }

  // Sort by group value in ascending byte order (UTF-8 byte order).
  const groups = Array.from(sumsBig.keys());
  const enc = new TextEncoder();
  groups.sort((a, b) => {
    const ba = enc.encode(a);
    const bb = enc.encode(b);
    const n = Math.min(ba.length, bb.length);
    for (let k = 0; k < n; k++) {
      if (ba[k] !== bb[k]) return ba[k] - bb[k];
    }
    return ba.length - bb.length;
  });

  const outParts: string[] = [];
  for (const g of groups) {
    outParts.push(g + "\t" + sumsBig.get(g)!.toString() + "\n");
  }
  await Deno.stdout.write(new TextEncoder().encode(outParts.join("")));
}

await main();

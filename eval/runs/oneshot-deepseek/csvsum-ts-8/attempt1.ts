const decoder = new TextDecoder();
const input: string = decoder.decode(await Deno.stdin.readable ? await readAll(Deno.stdin) : new Uint8Array());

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
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return out;
}

function parseCSV(text: string): string[][] | null {
  const records: string[][] = [];
  let i = 0;
  const n = text.length;
  let fields: string[] = [];
  let field = "";
  let fieldStarted = false;
  let inQuotes = false;
  let justClosedQuote = false;
  let recordHasContent = false;

  while (i < n) {
    const c = text[i];
    if (inQuotes) {
      if (c === '"') {
        if (i + 1 < n && text[i + 1] === '"') {
          field += '"';
          i += 2;
          continue;
        } else {
          inQuotes = false;
          justClosedQuote = true;
          i++;
          continue;
        }
      } else {
        field += c;
        i++;
        continue;
      }
    }

    if (justClosedQuote) {
      if (c === ',') {
        fields.push(field);
        field = "";
        fieldStarted = false;
        justClosedQuote = false;
        recordHasContent = true;
        i++;
        continue;
      } else if (c === '\n') {
        fields.push(field);
        records.push(fields);
        fields = [];
        field = "";
        fieldStarted = false;
        justClosedQuote = false;
        recordHasContent = false;
        i++;
        continue;
      } else if (i === n) {
        break;
      } else {
        return null;
      }
    }

    if (c === '"') {
      if (fieldStarted) return null;
      fieldStarted = true;
      inQuotes = true;
      recordHasContent = true;
      i++;
      continue;
    } else if (c === ',') {
      fields.push(field);
      field = "";
      fieldStarted = false;
      recordHasContent = true;
      i++;
      continue;
    } else if (c === '\n') {
      fields.push(field);
      records.push(fields);
      fields = [];
      field = "";
      fieldStarted = false;
      recordHasContent = false;
      i++;
      continue;
    } else {
      field += c;
      fieldStarted = true;
      recordHasContent = true;
      i++;
      continue;
    }
  }

  if (inQuotes) return null;
  if (justClosedQuote) {
    fields.push(field);
    records.push(fields);
  } else if (recordHasContent || fields.length > 0 || field.length > 0) {
    fields.push(field);
    records.push(fields);
  }

  return records;
}

function main() {
  const lines = input.split('\n');
  if (lines.length === 0) {
    console.log("ERR");
    return;
  }

  const firstLine = lines[0];
  const headerParts = firstLine.split(' ');
  if (headerParts.length !== 2) {
    console.log("ERR");
    return;
  }
  const [gName, vName] = headerParts;
  if (!gName || !vName) {
    console.log("ERR");
    return;
  }

  const rest = lines.slice(1).join('\n');
  const records = parseCSV(rest);
  if (records === null) {
    console.log("ERR");
    return;
  }

  if (records.length === 0) {
    console.log("ERR");
    return;
  }

  const header = records[0];
  const seen = new Set<string>();
  for (const h of header) {
    if (seen.has(h)) {
      console.log("ERR");
      return;
    }
    seen.add(h);
  }
  const gIdx = header.indexOf(gName);
  const vIdx = header.indexOf(vName);
  if (gIdx === -1 || vIdx === -1) {
    console.log("ERR");
    return;
  }

  const sums = new Map<string, number>();
  for (let r = 1; r < records.length; r++) {
    const rec = records[r];
    if (rec.length === 1 && rec[0] === "") continue;
    if (rec.length !== header.length) {
      console.log("ERR");
      return;
    }
    const v = rec[vIdx];
    if (!/^-?\d+$/.test(v)) {
      console.log("ERR");
      return;
    }
    const num = parseInt(v, 10);
    const g = rec[gIdx];
    sums.set(g, (sums.get(g) ?? 0) + num);
  }

  if (sums.size === 0) {
    return;
  }

  const encoder = new TextEncoder();
  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    const ea = encoder.encode(a);
    const eb = encoder.encode(b);
    const len = Math.min(ea.length, eb.length);
    for (let k = 0; k < len; k++) {
      if (ea[k] !== eb[k]) return ea[k] - eb[k];
    }
    return ea.length - eb.length;
  });

  const out: string[] = [];
  for (const k of keys) {
    out.push(k + "\t" + sums.get(k));
  }
  console.log(out.join("\n"));
}

main();

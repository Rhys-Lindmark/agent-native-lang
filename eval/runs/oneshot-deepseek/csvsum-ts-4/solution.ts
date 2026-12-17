function fail(): never {
  console.log("ERR");
  Deno.exit(0);
}

function parseCsv(text: string): string[][] {
  const records: string[][] = [];
  let fields: string[] = [];
  let field = "";
  let inQuotes = false;
  let fieldStarted = false;
  let i = 0;
  const n = text.length;

  function endField() {
    fields.push(field);
    field = "";
    fieldStarted = false;
  }

  function endRecord() {
    endField();
    if (!(fields.length === 1 && fields[0] === "")) {
      records.push(fields);
    }
    fields = [];
  }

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
          i++;
          if (i < n) {
            const nc = text[i];
            if (nc === ",") {
              endField();
              i++;
            } else if (nc === "\n") {
              endRecord();
              i++;
            } else {
              fail();
            }
          } else {
            endRecord();
          }
          continue;
        }
      } else {
        field += c;
        i++;
        continue;
      }
    } else {
      if (c === '"') {
        if (fieldStarted) {
          fail();
        }
        inQuotes = true;
        fieldStarted = true;
        i++;
        continue;
      } else if (c === ",") {
        endField();
        i++;
        continue;
      } else if (c === "\n") {
        endRecord();
        i++;
        continue;
      } else {
        field += c;
        fieldStarted = true;
        i++;
        continue;
      }
    }
  }

  if (inQuotes) {
    fail();
  }

  if (fieldStarted || field !== "" || fields.length > 0) {
    endRecord();
  }

  return records;
}

function readAllStdin(): Uint8Array {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = Deno.stdin.readSync(buf);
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

function main() {
  const raw = readAllStdin();
  const text = new TextDecoder().decode(raw);

  if (text.length === 0) {
    fail();
  }

  let firstNewline = text.indexOf("\n");
  let headerLine: string;
  let rest: string;
  if (firstNewline === -1) {
    headerLine = text;
    rest = "";
  } else {
    headerLine = text.slice(0, firstNewline);
    rest = text.slice(firstNewline + 1);
  }

  const parts = headerLine.split(" ");
  if (parts.length !== 2) fail();
  const G = parts[0];
  const V = parts[1];
  if (G.length === 0 || V.length === 0) fail();

  const records = parseCsv(rest);
  if (records.length === 0) fail();

  const header = records[0];
  const seen = new Set<string>();
  for (const h of header) {
    if (seen.has(h)) fail();
    seen.add(h);
  }
  if (!seen.has(G) || !seen.has(V)) fail();

  const gi = header.indexOf(G);
  const vi = header.indexOf(V);
  const width = header.length;

  const sums = new Map<string, bigint>();

  for (let r = 1; r < records.length; r++) {
    const rec = records[r];
    if (rec.length !== width) fail();
    const vField = rec[vi];
    if (!/^-?\d+$/.test(vField)) fail();
    const val = BigInt(vField);
    const gVal = rec[gi];
    const prev = sums.get(gVal);
    if (prev === undefined) {
      sums.set(gVal, val);
    } else {
      sums.set(gVal, prev + val);
    }
  }

  if (sums.size === 0) {
    return;
  }

  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    const ea = new TextEncoder().encode(a);
    const eb = new TextEncoder().encode(b);
    const len = Math.min(ea.length, eb.length);
    for (let i = 0; i < len; i++) {
      if (ea[i] !== eb[i]) return ea[i] - eb[i];
    }
    return ea.length - eb.length;
  });

  const out: string[] = [];
  for (const k of keys) {
    out.push(k + "\t" + sums.get(k)!.toString());
  }
  console.log(out.join("\n"));
}

main();

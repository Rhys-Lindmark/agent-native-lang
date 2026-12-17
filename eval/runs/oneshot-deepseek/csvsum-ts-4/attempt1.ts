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
    // skip record that is a single empty field (empty line)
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
          // closing quote
          inQuotes = false;
          i++;
          // next must be comma, newline, or end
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
            // end of input after closing quote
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
          // quote inside unquoted field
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

  // If there's leftover content (field or fields), end the last record
  if (fieldStarted || field !== "" || fields.length > 0) {
    endRecord();
  }

  return records;
}

function main() {
  const input = new TextDecoder().decode(Deno.readFileSync("/dev/stdin"));
  // Actually Deno.stdin reading:
  // We'll read all of stdin synchronously
  let raw: Uint8Array;
  try {
    raw = Deno.readAllSync(Deno.stdin);
  } catch {
    raw = new Uint8Array(0);
  }
  const text = new TextDecoder().decode(raw);

  if (text.length === 0) {
    fail();
  }

  // First line: G V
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
  // distinct header names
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
    // validate integer: optional -, then digits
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

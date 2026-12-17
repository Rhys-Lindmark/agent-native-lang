// deno run --allow-stdin main.ts

class CSVError extends Error {}

function parseCSV(input: string): string[][] {
  const records: string[][] = [];
  let i = 0;
  const n = input.length;
  let fields: string[] = [];
  let field = "";
  let inQuotes = false;
  let fieldStarted = false;
  let recordHasContent = false;

  while (i < n) {
    const ch = input[i];

    if (inQuotes) {
      if (ch === '"') {
        if (i + 1 < n && input[i + 1] === '"') {
          field += '"';
          i += 2;
        } else {
          inQuotes = false;
          i++;
          // After closing quote, next char must be , \n or end
          if (i < n) {
            const next = input[i];
            if (next === ',') {
              fields.push(field);
              field = "";
              fieldStarted = false;
              recordHasContent = true;
              i++;
            } else if (next === '\n') {
              fields.push(field);
              field = "";
              fieldStarted = false;
              recordHasContent = true;
              records.push(fields);
              fields = [];
              recordHasContent = false;
              i++;
            } else {
              throw new CSVError("invalid after quote");
            }
          } else {
            fields.push(field);
            field = "";
            fieldStarted = false;
            recordHasContent = true;
            records.push(fields);
            fields = [];
            recordHasContent = false;
          }
        }
      } else {
        field += ch;
        i++;
      }
    } else {
      if (ch === '"') {
        if (fieldStarted) throw new CSVError("quote in unquoted field");
        inQuotes = true;
        fieldStarted = true;
        i++;
      } else if (ch === ',') {
        fields.push(field);
        field = "";
        fieldStarted = false;
        recordHasContent = true;
        i++;
      } else if (ch === '\n') {
        // End of record
        // If record is a single empty field (empty line), skip
        if (!recordHasContent && fields.length === 0 && field === "") {
          // empty line - skip
          i++;
        } else {
          fields.push(field);
          field = "";
          fieldStarted = false;
          records.push(fields);
          fields = [];
          recordHasContent = false;
          i++;
        }
      } else {
        field += ch;
        fieldStarted = true;
        recordHasContent = true;
        i++;
      }
    }
  }

  if (inQuotes) throw new CSVError("unclosed quote");

  // Handle last record if any content
  if (fieldStarted || fields.length > 0 || field !== "") {
    fields.push(field);
    records.push(fields);
  }

  return records;
}

function main(): void {
  const input = new TextDecoder().decode(Deno.readAllSync(Deno.stdin));
  // Actually Deno 2: use Deno.stdin.readable
  // We'll use synchronous read via Deno.stdin.readable
}

// Deno 2 style
async function run(): Promise<void> {
  const chunks: Uint8Array[] = [];
  const reader = Deno.stdin.readable.getReader();
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
  }
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const buf = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    buf.set(c, off);
    off += c.length;
  }
  const input = new TextDecoder().decode(buf);

  try {
    // First line: G V
    const firstNewline = input.indexOf('\n');
    let headerLine: string;
    let rest: string;
    if (firstNewline === -1) {
      headerLine = input;
      rest = "";
    } else {
      headerLine = input.slice(0, firstNewline);
      rest = input.slice(firstNewline + 1);
    }

    const gvParts = headerLine.split(' ');
    if (gvParts.length !== 2) throw new CSVError("bad header line");
    const G = gvParts[0];
    const V = gvParts[1];
    if (G === "" || V === "") throw new CSVError("empty name");

    const records = parseCSV(rest);
    if (records.length === 0) {
      // No header record -> invalid
      throw new CSVError("no header");
    }

    const header = records[0];
    const seen = new Set<string>();
    for (const h of header) {
      if (seen.has(h)) throw new CSVError("dup header");
      seen.add(h);
    }
    const gIdx = header.indexOf(G);
    const vIdx = header.indexOf(V);
    if (gIdx === -1 || vIdx === -1) throw new CSVError("missing col");

    const sums = new Map<string, bigint>();
    const headerLen = header.length;

    for (let r = 1; r < records.length; r++) {
      const rec = records[r];
      if (rec.length !== headerLen) throw new CSVError("bad field count");
      const vStr = rec[vIdx];
      // Validate integer: optional -, then digits
      if (!/^-?\d+$/.test(vStr)) throw new CSVError("bad int");
      const num = BigInt(vStr);
      const g = rec[gIdx];
      const cur = sums.get(g);
      if (cur === undefined) {
        sums.set(g, num);
      } else {
        sums.set(g, cur + num);
      }
    }

    if (sums.size === 0) {
      // print nothing
      return;
    }

    // Sort by byte order of group value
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

    const outParts: string[] = [];
    for (const k of keys) {
      outParts.push(k + "\t" + sums.get(k)!.toString());
    }
    const out = outParts.join("\n") + "\n";
    Deno.stdout.writeSync(new TextEncoder().encode(out));
  } catch (e) {
    if (e instanceof CSVError) {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    } else {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    }
  }
}

await run();

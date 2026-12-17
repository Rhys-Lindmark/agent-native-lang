// Sum a numeric CSV column grouped by another column.
// Reads stdin, writes stdout. Prints "ERR" on any invalid input.

const decoder = new TextDecoder();
const inputBytes = await Deno.stdin.readable.getReader().read();
// Read all of stdin
async function readAll(): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  const reader = Deno.stdin.readable.getReader();
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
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

const bytes = await readAll();
const text = decoder.decode(bytes);

// Parse CSV into records (array of arrays of strings).
// Returns null on invalid.
function parseCSV(s: string): string[][] | null {
  const records: string[][] = [];
  let i = 0;
  const n = s.length;

  // We'll parse record by record.
  while (i < n) {
    // Skip empty line: a record that is a single empty field.
    // But careful: an empty line means "\n" with nothing before it.
    // We handle at record start: if s[i] === '\n', that's an empty record -> skip.
    // However, we must also consider that a record could be just "" (empty unquoted field) followed by newline — that's also an empty line.
    // Per spec: "A record that is a single empty field (an empty line) is skipped."
    // So if the line is empty (just "\n"), skip.
    // But if line is `""` (quoted empty), that's a single field with value "" — is that "empty line"? The spec says "single empty field (an empty line)". An empty line is literally no characters before newline. A quoted empty field is not an empty line. So we distinguish.
    // We'll check: if s[i] === '\n', skip it (empty line).
    // If s[i] === '\r'? Spec doesn't mention \r. We'll treat \r as regular char? Probably not present. We'll ignore \r handling; assume only \n.
    if (s[i] === '\n') {
      i++;
      continue;
    }

    // Parse one record.
    const fields: string[] = [];
    let recordDone = false;
    while (!recordDone) {
      // Parse one field starting at i.
      if (i < n && s[i] === '"') {
        // Quoted field.
        i++; // skip opening quote
        let val = "";
        let closed = false;
        while (i < n) {
          const c = s[i];
          if (c === '"') {
            if (i + 1 < n && s[i + 1] === '"') {
              val += '"';
              i += 2;
            } else {
              // closing quote
              i++;
              closed = true;
              break;
            }
          } else {
            val += c;
            i++;
          }
        }
        if (!closed) return null; // unclosed quote
        // After closing quote, must be comma, newline, or end.
        if (i < n && s[i] !== ',' && s[i] !== '\n') return null;
        fields.push(val);
        if (i >= n) {
          recordDone = true;
        } else if (s[i] === ',') {
          i++;
          // continue to next field
        } else if (s[i] === '\n') {
          i++;
          recordDone = true;
        }
      } else {
        // Unquoted field.
        let val = "";
        while (i < n && s[i] !== ',' && s[i] !== '\n') {
          if (s[i] === '"') return null; // quote inside unquoted field
          val += s[i];
          i++;
        }
        fields.push(val);
        if (i >= n) {
          recordDone = true;
        } else if (s[i] === ',') {
          i++;
          // continue to next field
        } else if (s[i] === '\n') {
          i++;
          recordDone = true;
        }
      }
    }
    records.push(fields);
  }

  return records;
}

function main(): void {
  // First line: "G V"
  const firstNewline = text.indexOf('\n');
  let headerLine: string;
  let rest: string;
  if (firstNewline === -1) {
    headerLine = text;
    rest = "";
  } else {
    headerLine = text.slice(0, firstNewline);
    rest = text.slice(firstNewline + 1);
  }

  // Parse G V
  const parts = headerLine.split(' ');
  if (parts.length !== 2) {
    console.log("ERR");
    return;
  }
  const G = parts[0];
  const V = parts[1];
  if (G.length === 0 || V.length === 0) {
    console.log("ERR");
    return;
  }

  // Parse CSV of rest
  const records = parseCSV(rest);
  if (records === null) {
    console.log("ERR");
    return;
  }

  if (records.length === 0) {
    // No header record at all
    console.log("ERR");
    return;
  }

  const header = records[0];
  // Header names must be distinct
  const headerSet = new Set<string>();
  for (const h of header) {
    if (headerSet.has(h)) {
      console.log("ERR");
      return;
    }
    headerSet.add(h);
  }
  // Must include G and V
  const gIdx = header.indexOf(G);
  const vIdx = header.indexOf(V);
  if (gIdx === -1 || vIdx === -1) {
    console.log("ERR");
    return;
  }

  const dataRecords = records.slice(1);
  if (dataRecords.length === 0) {
    // Print nothing
    return;
  }

  const sums = new Map<string, bigint>();

  for (const rec of dataRecords) {
    if (rec.length !== header.length) {
      console.log("ERR");
      return;
    }
    const vStr = rec[vIdx];
    // Validate integer: optional '-', then digits.
    if (!/^-?\d+$/.test(vStr)) {
      console.log("ERR");
      return;
    }
    const vVal = BigInt(vStr);
    const gVal = rec[gIdx];
    const cur = sums.get(gVal);
    if (cur === undefined) {
      sums.set(gVal, vVal);
    } else {
      sums.set(gVal, cur + vVal);
    }
  }

  // Sort by group value in ascending byte order.
  // Byte order = compare UTF-8 bytes. For strings, comparing code units may differ from byte order for non-ASCII.
  // We'll compare UTF-8 bytes.
  const encoder = new TextEncoder();
  const entries = Array.from(sums.entries());
  entries.sort((a, b) => {
    const ba = encoder.encode(a[0]);
    const bb = encoder.encode(b[0]);
    const len = Math.min(ba.length, bb.length);
    for (let k = 0; k < len; k++) {
      if (ba[k] !== bb[k]) return ba[k] - bb[k];
    }
    return ba.length - bb.length;
  });

  const outParts: string[] = [];
  for (const [g, s] of entries) {
    outParts.push(g + "\t" + s.toString());
  }
  if (outParts.length > 0) {
    console.log(outParts.join("\n"));
  }
}

main();

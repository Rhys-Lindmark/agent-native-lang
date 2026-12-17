// Sum a numeric CSV column grouped by another column.
// Reads stdin, writes stdout. Prints "ERR" on any invalid input.

const decoder = new TextDecoder();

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

  while (i < n) {
    // Skip empty line: a record that is a single empty field (an empty line).
    if (s[i] === '\n') {
      i++;
      continue;
    }

    const fields: string[] = [];
    let recordDone = false;
    while (!recordDone) {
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
              i++;
              closed = true;
              break;
            }
          } else {
            val += c;
            i++;
          }
        }
        if (!closed) return null;
        if (i < n && s[i] !== ',' && s[i] !== '\n') return null;
        fields.push(val);
        if (i >= n) {
          recordDone = true;
        } else if (s[i] === ',') {
          i++;
        } else if (s[i] === '\n') {
          i++;
          recordDone = true;
        }
      } else {
        // Unquoted field.
        let val = "";
        while (i < n && s[i] !== ',' && s[i] !== '\n') {
          if (s[i] === '"') return null;
          val += s[i];
          i++;
        }
        fields.push(val);
        if (i >= n) {
          recordDone = true;
        } else if (s[i] === ',') {
          i++;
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
  const headerSet = new Set<string>();
  for (const h of header) {
    if (headerSet.has(h)) {
      console.log("ERR");
      return;
    }
    headerSet.add(h);
  }
  const gIdx = header.indexOf(G);
  const vIdx = header.indexOf(V);
  if (gIdx === -1 || vIdx === -1) {
    console.log("ERR");
    return;
  }

  const dataRecords = records.slice(1);
  if (dataRecords.length === 0) {
    return;
  }

  const sums = new Map<string, bigint>();

  for (const rec of dataRecords) {
    if (rec.length !== header.length) {
      console.log("ERR");
      return;
    }
    const vStr = rec[vIdx];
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

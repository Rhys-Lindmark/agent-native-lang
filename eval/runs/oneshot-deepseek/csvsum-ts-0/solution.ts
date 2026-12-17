// deno run --allow-stdin program.ts

async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(4096);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  const total = chunks.reduce((s, c) => s + c.length, 0);
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return new TextDecoder().decode(out);
}

class CsvError extends Error {}

function parseCsv(text: string): string[][] {
  const records: string[][] = [];
  const n = text.length;

  function parseRecord(start: number): [string[], number] {
    const fields: string[] = [];
    let pos = start;

    if (pos >= n) {
      return [fields, pos];
    }

    while (true) {
      if (pos < n && text[pos] === '"') {
        // Quoted field
        pos++;
        let val = "";
        while (true) {
          if (pos >= n) throw new CsvError("unterminated quote");
          const ch = text[pos];
          if (ch === '"') {
            if (pos + 1 < n && text[pos + 1] === '"') {
              val += '"';
              pos += 2;
            } else {
              pos++;
              break;
            }
          } else {
            val += ch;
            pos++;
          }
        }
        if (pos < n) {
          const ch = text[pos];
          if (ch === ',') {
            fields.push(val);
            pos++;
            continue;
          } else if (ch === '\n') {
            fields.push(val);
            pos++;
            return [fields, pos];
          } else {
            throw new CsvError("bad char after quote");
          }
        } else {
          fields.push(val);
          return [fields, pos];
        }
      } else {
        // Unquoted field
        let val = "";
        while (pos < n) {
          const ch = text[pos];
          if (ch === ',') {
            fields.push(val);
            pos++;
            break;
          } else if (ch === '\n') {
            fields.push(val);
            pos++;
            return [fields, pos];
          } else if (ch === '"') {
            throw new CsvError("quote in unquoted");
          } else {
            val += ch;
            pos++;
          }
        }
        if (pos >= n) {
          fields.push(val);
          return [fields, pos];
        }
        continue;
      }
    }
  }

  let pos = 0;
  while (pos < n) {
    if (text[pos] === '\n') {
      pos++;
      continue;
    }
    if (pos >= n) break;
    const [fields, nextPos] = parseRecord(pos);
    records.push(fields);
    pos = nextPos;
  }

  return records;
}

async function main() {
  try {
    const input = await readAllStdin();

    const firstNl = input.indexOf('\n');
    let headerLine: string;
    let rest: string;
    if (firstNl === -1) {
      headerLine = input;
      rest = "";
    } else {
      headerLine = input.slice(0, firstNl);
      rest = input.slice(firstNl + 1);
    }

    const parts = headerLine.split(' ');
    if (parts.length !== 2) throw new CsvError("bad G V line");
    const G = parts[0];
    const V = parts[1];
    if (G === "" || V === "") throw new CsvError("empty G or V");

    const records = parseCsv(rest);
    if (records.length === 0) {
      throw new CsvError("no header");
    }

    const header = records[0];
    const seen = new Set<string>();
    for (const h of header) {
      if (seen.has(h)) throw new CsvError("duplicate header");
      seen.add(h);
    }
    const gIdx = header.indexOf(G);
    const vIdx = header.indexOf(V);
    if (gIdx === -1 || vIdx === -1) throw new CsvError("missing G or V");

    const sums = new Map<string, number>();
    for (let r = 1; r < records.length; r++) {
      const rec = records[r];
      if (rec.length !== header.length) throw new CsvError("wrong field count");
      const gVal = rec[gIdx];
      const vStr = rec[vIdx];
      if (!/^-?\d+$/.test(vStr)) throw new CsvError("bad integer");
      const vNum = parseInt(vStr, 10);
      if (!Number.isSafeInteger(vNum)) throw new CsvError("integer too large");
      const prev = sums.get(gVal) ?? 0;
      const newSum = prev + vNum;
      if (!Number.isSafeInteger(newSum)) throw new CsvError("sum overflow");
      sums.set(gVal, newSum);
    }

    const keys = Array.from(sums.keys());
    keys.sort((a, b) => {
      const ba = new TextEncoder().encode(a);
      const bb = new TextEncoder().encode(b);
      const len = Math.min(ba.length, bb.length);
      for (let i = 0; i < len; i++) {
        if (ba[i] !== bb[i]) return ba[i] - bb[i];
      }
      return ba.length - bb.length;
    });

    const outLines: string[] = [];
    for (const k of keys) {
      outLines.push(`${k}\t${sums.get(k)}`);
    }
    if (outLines.length > 0) {
      console.log(outLines.join('\n'));
    }
  } catch (_e) {
    console.log("ERR");
  }
}

await main();

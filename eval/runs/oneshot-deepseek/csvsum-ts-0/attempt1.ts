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

type Field = { value: string; quoted: boolean };

class CsvError extends Error {}

function parseCsv(text: string): string[][] {
  const records: string[][] = [];
  let i = 0;
  const n = text.length;

  // Parse a single record. Returns [fields, nextIndex].
  // nextIndex points to the char after the record terminator (or n).
  function parseRecord(start: number): [string[], number] {
    const fields: string[] = [];
    let pos = start;

    // Handle empty line / EOF
    if (pos >= n) {
      return [fields, pos];
    }

    while (true) {
      // Parse one field starting at pos
      if (pos < n && text[pos] === '"') {
        // Quoted field
        pos++; // skip opening quote
        let val = "";
        while (true) {
          if (pos >= n) {
            throw new CsvError("unterminated quote");
          }
          const ch = text[pos];
          if (ch === '"') {
            if (pos + 1 < n && text[pos + 1] === '"') {
              val += '"';
              pos += 2;
            } else {
              pos++; // skip closing quote
              break;
            }
          } else {
            val += ch;
            pos++;
          }
        }
        // After closing quote, must be comma, newline, or EOF
        if (pos < n) {
          const ch = text[pos];
          if (ch === ',') {
            fields.push(val);
            pos++;
            continue; // next field
          } else if (ch === '\n') {
            fields.push(val);
            pos++;
            return [fields, pos];
          } else if (ch === '\r') {
            // Treat \r\n? Task says records end with \n. But some inputs may have \r\n.
            // Task says: Records end with a newline (\n). So \r not a terminator.
            // However, to be strict, only \n is terminator. \r is just a char? 
            // Actually task says records end with \n. So \r is part of field? 
            // But \r inside quoted is literal. Unquoted \r should be invalid? 
            // Task doesn't mention \r. We'll treat only \n as terminator.
            throw new CsvError("unexpected char after quote");
          } else {
            throw new CsvError("unexpected char after quote");
          }
        } else {
          // EOF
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
            break; // next field
          } else if (ch === '\n') {
            fields.push(val);
            pos++;
            return [fields, pos];
          } else if (ch === '"') {
            throw new CsvError("quote in unquoted field");
          } else {
            val += ch;
            pos++;
          }
        }
        if (pos >= n) {
          // EOF without newline
          fields.push(val);
          return [fields, pos];
        }
        // If we broke out due to comma, continue to next field
        // If we returned due to newline, we already returned.
        // So check: did we break due to comma?
        // We need to distinguish. Let's restructure.
        // Actually above logic is messy. Let's rewrite cleanly.
      }
    }
  }

  // Rewrite parseRecord cleanly
  function parseRecord2(start: number): [string[], number] {
    const fields: string[] = [];
    let pos = start;

    if (pos >= n) {
      return [fields, pos];
    }

    while (true) {
      // Parse one field
      if (pos < n && text[pos] === '"') {
        // Quoted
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
        // After closing quote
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
        // Unquoted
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
        // If we broke due to comma, continue loop
        // If we returned due to newline, already returned.
        // We need to know if we broke due to comma.
        // In the while loop, we break only on comma. So if we reach here,
        // we broke due to comma, so continue.
        continue;
      }
    }
  }

  // Parse all records
  let pos = 0;
  while (pos < n) {
    // Skip empty lines (single empty field)
    // But careful: a record that is a single empty field (empty line) is skipped.
    // That means a line with just "\n" is skipped.
    // But what about a line with just ""? That's a quoted empty field, not skipped.
    // We need to check if the record is empty line.
    // We'll parse record, then check if it's a single empty field (unquoted empty).
    // But we need to know if the field was quoted or not to distinguish?
    // Task says: "A record that is a single empty field (an empty line) is skipped."
    // That means an empty line (just \n) is skipped. A line with "" (quoted empty) is NOT skipped?
    // Actually "single empty field" could mean the field is empty string, regardless of quoting?
    // But "an empty line" clarifies: it's a line with no characters before newline.
    // So we should skip lines that are just "\n" (or EOF with nothing).
    // We can check: if the record starts with \n or is at EOF, skip.
    // But careful: a record could be just "" followed by \n? That's a quoted empty field, not an empty line.
    // So we need to detect empty line before parsing.
    // Let's check: if pos < n and text[pos] === '\n', skip it.
    if (pos < n && text[pos] === '\n') {
      pos++;
      continue;
    }
    // Also if pos >= n, break
    if (pos >= n) break;

    const [fields, nextPos] = parseRecord2(pos);
    records.push(fields);
    pos = nextPos;
  }

  return records;
}

function main() {
  try {
    const input = await readAllStdin();
    // Parse first line: G V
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

    // Parse G V
    const parts = headerLine.split(' ');
    if (parts.length !== 2) throw new CsvError("bad G V line");
    const G = parts[0];
    const V = parts[1];
    if (G === "" || V === "") throw new CsvError("empty G or V");

    // Parse CSV from rest
    const records = parseCsv(rest);
    if (records.length === 0) {
      // No header? But rest may be empty. Then no header -> invalid?
      // Task says: The first record is the header. So we need at least one record.
      // If rest is empty, there's no header -> invalid.
      throw new CsvError("no header");
    }

    // First record is header
    const header = records[0];
    // Check distinct
    const seen = new Set<string>();
    for (const h of header) {
      if (seen.has(h)) throw new CsvError("duplicate header");
      seen.add(h);
    }
    // Check G and V in header
    const gIdx = header.indexOf(G);
    const vIdx = header.indexOf(V);
    if (gIdx === -1 || vIdx === -1) throw new CsvError("missing G or V");

    // Process data records
    const sums = new Map<string, number>();
    for (let r = 1; r < records.length; r++) {
      const rec = records[r];
      if (rec.length !== header.length) throw new CsvError("wrong field count");
      const gVal = rec[gIdx];
      const vStr = rec[vIdx];
      // Validate integer
      if (!/^-?\d+$/.test(vStr)) throw new CsvError("bad integer");
      const vNum = parseInt(vStr, 10);
      if (!Number.isSafeInteger(vNum)) throw new CsvError("integer too large");
      const prev = sums.get(gVal) ?? 0;
      const newSum = prev + vNum;
      if (!Number.isSafeInteger(newSum)) throw new CsvError("sum overflow");
      sums.set(gVal, newSum);
    }

    // Output
    const keys = Array.from(sums.keys());
    keys.sort((a, b) => {
      // byte order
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
    // If no data records, print nothing (already handled)
  } catch (e) {
    if (e instanceof CsvError) {
      console.log("ERR");
    } else {
      console.log("ERR");
    }
  }
}

main();

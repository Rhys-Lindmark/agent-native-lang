import * as fs from "fs";

function parseCSV(input: string): string[][] | null {
  const records: string[][] = [];
  let i = 0;
  const n = input.length;

  while (i < n) {
    // Check for empty line (single empty field) - a record that is just "\n"
    // We need to parse a record starting at position i
    const fields: string[] = [];
    let recordDone = false;

    // Parse fields until end of record
    while (!recordDone) {
      if (i >= n) {
        // End of input while expecting a field - this is a field at end
        fields.push("");
        recordDone = true;
        break;
      }

      const ch = input[i];

      if (ch === '"') {
        // Quoted field
        i++; // skip opening quote
        let field = "";
        let closed = false;
        while (i < n) {
          const c = input[i];
          if (c === '"') {
            if (i + 1 < n && input[i + 1] === '"') {
              field += '"';
              i += 2;
            } else {
              // closing quote
              i++;
              closed = true;
              break;
            }
          } else {
            field += c;
            i++;
          }
        }
        if (!closed) {
          return null; // unclosed quote
        }
        // After closing quote, must be comma, newline, or end of input
        if (i < n) {
          const next = input[i];
          if (next === ',') {
            fields.push(field);
            i++; // skip comma
            // continue to next field
          } else if (next === '\n') {
            fields.push(field);
            i++; // skip newline
            recordDone = true;
          } else {
            return null; // invalid char after closing quote
          }
        } else {
          fields.push(field);
          recordDone = true;
        }
      } else if (ch === ',') {
        // empty unquoted field
        fields.push("");
        i++;
      } else if (ch === '\n') {
        // end of record with empty field before newline
        fields.push("");
        i++;
        recordDone = true;
      } else {
        // unquoted field
        let field = "";
        while (i < n) {
          const c = input[i];
          if (c === ',') {
            break;
          } else if (c === '\n') {
            break;
          } else if (c === '"') {
            return null; // quote inside unquoted field
          } else {
            field += c;
            i++;
          }
        }
        fields.push(field);
        if (i < n) {
          if (input[i] === ',') {
            i++; // skip comma, continue
          } else if (input[i] === '\n') {
            i++;
            recordDone = true;
          }
        } else {
          recordDone = true;
        }
      }
    }

    // Check if this is an empty line (single empty field) - skip it
    if (fields.length === 1 && fields[0] === "") {
      // skip empty line
      continue;
    }

    records.push(fields);
  }

  return records;
}

function isValidInteger(s: string): boolean {
  if (s.length === 0) return false;
  let start = 0;
  if (s[0] === '-') {
    start = 1;
    if (s.length === 1) return false;
  }
  for (let i = start; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

function main(): void {
  const input = fs.readFileSync(0, "utf8");

  // First line is "G V"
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

  const parts = headerLine.split(' ');
  if (parts.length !== 2 || parts[0] === "" || parts[1] === "") {
    process.stdout.write("ERR\n");
    return;
  }
  const gName = parts[0];
  const vName = parts[1];

  const records = parseCSV(rest);
  if (records === null) {
    process.stdout.write("ERR\n");
    return;
  }

  if (records.length === 0) {
    process.stdout.write("ERR\n");
    return;
  }

  const header = records[0];
  // Check header names distinct
  const seen = new Set<string>();
  for (const h of header) {
    if (seen.has(h)) {
      process.stdout.write("ERR\n");
      return;
    }
    seen.add(h);
  }

  const gIdx = header.indexOf(gName);
  const vIdx = header.indexOf(vName);
  if (gIdx === -1 || vIdx === -1) {
    process.stdout.write("ERR\n");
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
      process.stdout.write("ERR\n");
      return;
    }
    const vStr = rec[vIdx];
    if (!isValidInteger(vStr)) {
      process.stdout.write("ERR\n");
      return;
    }
    const gVal = rec[gIdx];
    const vVal = BigInt(vStr);
    const cur = sums.get(gVal);
    if (cur === undefined) {
      sums.set(gVal, vVal);
    } else {
      sums.set(gVal, cur + vVal);
    }
  }

  // Sort keys in ascending byte order (UTF-8 byte order)
  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    const ba = Buffer.from(a, 'utf8');
    const bb = Buffer.from(b, 'utf8');
    return Buffer.compare(ba, bb);
  });

  const outLines: string[] = [];
  for (const k of keys) {
    outLines.push(k + "\t" + sums.get(k)!.toString());
  }
  if (outLines.length > 0) {
    process.stdout.write(outLines.join("\n") + "\n");
  }
}

main();

// Sum a numeric CSV column grouped by another column.
// Reads stdin, writes stdout. Prints "ERR" on any invalid input.

function main(): void {
  const decoder = new TextDecoder();
  const raw = decoder.decode(Deno.readAllSync(Deno.stdin));

  // Parse the first line: "G V"
  let pos = 0;
  const n = raw.length;

  // Find end of first line
  let firstLineEnd = raw.indexOf("\n");
  if (firstLineEnd === -1) firstLineEnd = n;
  const firstLine = raw.slice(0, firstLineEnd);
  // First line must be exactly "G V" (names separated by one space, no extra)
  // Names: we just need to split by single space. G and V must be non-empty and distinct.
  // We'll validate more strictly: exactly one space, both parts non-empty.
  const spaceIdx = firstLine.indexOf(" ");
  if (spaceIdx === -1) {
    console.log("ERR");
    return;
  }
  const gName = firstLine.slice(0, spaceIdx);
  const vName = firstLine.slice(spaceIdx + 1);
  if (gName.length === 0 || vName.length === 0) {
    console.log("ERR");
    return;
  }
  // Ensure only one space? The spec says "separated by one space". Let's require exactly one space.
  if (vName.includes(" ") || gName.includes(" ")) {
    console.log("ERR");
    return;
  }
  if (gName === vName) {
    console.log("ERR");
    return;
  }

  // Advance pos past first line
  pos = firstLineEnd < n ? firstLineEnd + 1 : n;

  // Now parse CSV records from pos onward.
  // We'll write a CSV parser that returns records (array of fields) or error.

  type ParseResult = { ok: true; records: string[][] } | { ok: false };

  function parseCsv(start: number): ParseResult {
    const records: string[][] = [];
    let i = start;
    const len = raw.length;

    while (i < len) {
      // Check for empty line: a record that is a single empty field (an empty line) is skipped.
      // An empty line means: next char is '\n' (or end of input with nothing).
      if (raw[i] === "\n") {
        // empty line, skip
        i++;
        continue;
      }

      // Parse one record
      const fields: string[] = [];
      let recordDone = false;

      while (!recordDone) {
        // Parse one field
        let field = "";
        if (i < len && raw[i] === '"') {
          // Quoted field
          i++; // skip opening quote
          let closed = false;
          while (i < len) {
            const c = raw[i];
            if (c === '"') {
              if (i + 1 < len && raw[i + 1] === '"') {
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
            return { ok: false };
          }
          // After closing quote, must be comma, newline, or end of input
          if (i < len) {
            const c = raw[i];
            if (c === ",") {
              fields.push(field);
              i++;
              continue;
            } else if (c === "\n") {
              fields.push(field);
              i++;
              recordDone = true;
              break;
            } else {
              return { ok: false };
            }
          } else {
            // end of input
            fields.push(field);
            recordDone = true;
            break;
          }
        } else {
          // Unquoted field
          while (i < len) {
            const c = raw[i];
            if (c === ",") {
              break;
            } else if (c === "\n") {
              break;
            } else if (c === '"') {
              // quote inside unquoted field -> invalid
              return { ok: false };
            } else {
              field += c;
              i++;
            }
          }
          fields.push(field);
          if (i < len) {
            if (raw[i] === ",") {
              i++;
              continue;
            } else if (raw[i] === "\n") {
              i++;
              recordDone = true;
              break;
            }
          } else {
            recordDone = true;
            break;
          }
        }
      }

      records.push(fields);
    }

    return { ok: true, records };
  }

  const parsed = parseCsv(pos);
  if (!parsed.ok) {
    console.log("ERR");
    return;
  }

  const records = parsed.records;

  // First record is the header.
  if (records.length === 0) {
    // No header at all -> invalid (header must exist)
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
  if (!headerSet.has(gName) || !headerSet.has(vName)) {
    console.log("ERR");
    return;
  }

  const gIdx = header.indexOf(gName);
  const vIdx = header.indexOf(vName);

  const dataRecords = records.slice(1);

  // If no data records, print nothing
  if (dataRecords.length === 0) {
    return;
  }

  // Validate each data record and sum
  const sums = new Map<string, bigint>();

  for (const rec of dataRecords) {
    if (rec.length !== header.length) {
      console.log("ERR");
      return;
    }
    const vStr = rec[vIdx];
    // V must be an integer: optional '-', then digits
    if (!/^-?\d+$/.test(vStr)) {
      console.log("ERR");
      return;
    }
    // Parse as bigint to avoid overflow
    let val: bigint;
    try {
      val = BigInt(vStr);
    } catch {
      console.log("ERR");
      return;
    }
    const gVal = rec[gIdx];
    const prev = sums.get(gVal);
    if (prev === undefined) {
      sums.set(gVal, val);
    } else {
      sums.set(gVal, prev + val);
    }
  }

  // Sort group values in ascending byte order
  const groups = Array.from(sums.keys());
  groups.sort((a, b) => {
    // Compare by UTF-8 bytes
    const ab = new TextEncoder().encode(a);
    const bb = new TextEncoder().encode(b);
    const minLen = Math.min(ab.length, bb.length);
    for (let k = 0; k < minLen; k++) {
      if (ab[k] !== bb[k]) return ab[k] - bb[k];
    }
    return ab.length - bb.length;
  });

  // Output
  const outParts: string[] = [];
  for (const g of groups) {
    outParts.push(g + "\t" + sums.get(g)!.toString());
  }
  if (outParts.length > 0) {
    console.log(outParts.join("\n"));
  }
}

main();

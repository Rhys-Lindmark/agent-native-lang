// Sum a numeric CSV column grouped by another column.
// Reads stdin, writes stdout. Prints "ERR" on any invalid input.

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  for await (const chunk of Deno.stdin.readable) {
    chunks.push(chunk);
  }
  // Concatenate
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const all = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  const raw = decoder.decode(all);

  // Parse the first line: "G V"
  let pos = 0;
  const n = raw.length;

  // Find end of first line
  let firstLineEnd = raw.indexOf("\n");
  if (firstLineEnd === -1) firstLineEnd = n;
  const firstLine = raw.slice(0, firstLineEnd);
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
  if (vName.includes(" ") || gName.includes(" ")) {
    console.log("ERR");
    return;
  }
  if (gName === vName) {
    console.log("ERR");
    return;
  }

  pos = firstLineEnd < n ? firstLineEnd + 1 : n;

  type ParseResult = { ok: true; records: string[][] } | { ok: false };

  function parseCsv(start: number): ParseResult {
    const records: string[][] = [];
    let i = start;
    const len = raw.length;

    while (i < len) {
      if (raw[i] === "\n") {
        i++;
        continue;
      }

      const fields: string[] = [];
      let recordDone = false;

      while (!recordDone) {
        let field = "";
        if (i < len && raw[i] === '"') {
          i++;
          let closed = false;
          while (i < len) {
            const c = raw[i];
            if (c === '"') {
              if (i + 1 < len && raw[i + 1] === '"') {
                field += '"';
                i += 2;
              } else {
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
            fields.push(field);
            recordDone = true;
            break;
          }
        } else {
          while (i < len) {
            const c = raw[i];
            if (c === ",") {
              break;
            } else if (c === "\n") {
              break;
            } else if (c === '"') {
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

  if (!headerSet.has(gName) || !headerSet.has(vName)) {
    console.log("ERR");
    return;
  }

  const gIdx = header.indexOf(gName);
  const vIdx = header.indexOf(vName);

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

  const groups = Array.from(sums.keys());
  const encoder = new TextEncoder();
  groups.sort((a, b) => {
    const ab = encoder.encode(a);
    const bb = encoder.encode(b);
    const minLen = Math.min(ab.length, bb.length);
    for (let k = 0; k < minLen; k++) {
      if (ab[k] !== bb[k]) return ab[k] - bb[k];
    }
    return ab.length - bb.length;
  });

  const outParts: string[] = [];
  for (const g of groups) {
    outParts.push(g + "\t" + sums.get(g)!.toString());
  }
  if (outParts.length > 0) {
    console.log(outParts.join("\n"));
  }
}

await main();

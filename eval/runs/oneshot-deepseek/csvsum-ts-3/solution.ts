async function parseCSV(input: string): string[][] | null {
  const records: string[][] = [];
  let i = 0;
  const n = input.length;

  while (i < n) {
    // Skip empty lines (single empty field records)
    if (input[i] === "\n") {
      i++;
      continue;
    }

    const fields: string[] = [];
    let recordDone = false;

    while (!recordDone) {
      if (i >= n) {
        recordDone = true;
        break;
      }

      if (input[i] === '"') {
        // Quoted field
        i++; // skip opening quote
        let val = "";
        let closed = false;
        while (i < n) {
          const c = input[i];
          if (c === '"') {
            if (i + 1 < n && input[i + 1] === '"') {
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
        if (!closed) return null; // unterminated quote
        // After closing quote: must be comma, newline, or EOF
        if (i < n) {
          const c = input[i];
          if (c === ",") {
            i++;
            fields.push(val);
            continue;
          } else if (c === "\n") {
            i++;
            fields.push(val);
            recordDone = true;
            break;
          } else {
            return null; // invalid char after closing quote
          }
        } else {
          fields.push(val);
          recordDone = true;
          break;
        }
      } else {
        // Unquoted field
        let val = "";
        let endField = false;
        while (i < n && !endField) {
          const c = input[i];
          if (c === ",") {
            i++;
            endField = true;
          } else if (c === "\n") {
            i++;
            endField = true;
            recordDone = true;
          } else if (c === '"') {
            return null; // quote inside unquoted field
          } else {
            val += c;
            i++;
          }
        }
        fields.push(val);
        if (i >= n) {
          recordDone = true;
        }
      }
    }

    // Skip empty line (single empty field)
    if (fields.length === 1 && fields[0] === "") {
      continue;
    }

    records.push(fields);
  }

  return records;
}

async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const all = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  return new TextDecoder().decode(all);
}

async function mainAsync(): Promise<void> {
  const input = await readAllStdin();

  // Parse first line: G V
  const firstNl = input.indexOf("\n");
  let headerLine: string;
  let rest: string;
  if (firstNl === -1) {
    headerLine = input;
    rest = "";
  } else {
    headerLine = input.slice(0, firstNl);
    rest = input.slice(firstNl + 1);
  }

  const parts = headerLine.split(" ");
  if (parts.length !== 2 || parts[0] === "" || parts[1] === "") {
    console.log("ERR");
    return;
  }
  const G = parts[0];
  const V = parts[1];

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
  const seen = new Set<string>();
  for (const h of header) {
    if (seen.has(h)) {
      console.log("ERR");
      return;
    }
    seen.add(h);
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
    const gVal = rec[gIdx];
    const vNum = BigInt(vStr);
    const cur = sums.get(gVal);
    if (cur === undefined) {
      sums.set(gVal, vNum);
    } else {
      sums.set(gVal, cur + vNum);
    }
  }

  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    const enc = new TextEncoder();
    const ba = enc.encode(a);
    const bb = enc.encode(b);
    const len = Math.min(ba.length, bb.length);
    for (let i = 0; i < len; i++) {
      if (ba[i] !== bb[i]) return ba[i] - bb[i];
    }
    return ba.length - bb.length;
  });

  const outParts: string[] = [];
  for (const k of keys) {
    outParts.push(k + "\t" + sums.get(k)!.toString());
  }
  if (outParts.length > 0) {
    console.log(outParts.join("\n"));
  }
}

await mainAsync();

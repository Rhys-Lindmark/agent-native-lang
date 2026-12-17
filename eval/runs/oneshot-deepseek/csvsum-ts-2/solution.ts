// CSV group-sum program for Deno 2
// Reads stdin, writes stdout. Prints "ERR" on any invalid input.

function err(): never {
  console.log("ERR");
  Deno.exit(0);
}

// Read all of stdin (Deno 2 API)
const chunks: Uint8Array[] = [];
for await (const chunk of Deno.stdin.readable) {
  chunks.push(chunk);
}
let total = 0;
for (const c of chunks) total += c.length;
const inputBytes = new Uint8Array(total);
let off = 0;
for (const c of chunks) {
  inputBytes.set(c, off);
  off += c.length;
}
const input = new TextDecoder().decode(inputBytes);

// Parse CSV records
function parseCSV(s: string): string[][] {
  const records: string[][] = [];
  let fields: string[] = [];
  let field = "";
  let i = 0;
  const n = s.length;
  let fieldStarted = false;
  let inQuotes = false;

  while (i < n) {
    const c = s[i];

    if (inQuotes) {
      if (c === '"') {
        if (i + 1 < n && s[i + 1] === '"') {
          field += '"';
          i += 2;
        } else {
          const next = i + 1 < n ? s[i + 1] : null;
          if (next === null || next === "," || next === "\n") {
            inQuotes = false;
            i++;
          } else {
            err();
          }
        }
      } else {
        field += c;
        i++;
      }
    } else {
      if (c === '"') {
        if (fieldStarted || field.length > 0) {
          err();
        }
        inQuotes = true;
        fieldStarted = true;
        i++;
      } else if (c === ",") {
        fields.push(field);
        field = "";
        fieldStarted = false;
        i++;
      } else if (c === "\n") {
        fields.push(field);
        records.push(fields);
        fields = [];
        field = "";
        fieldStarted = false;
        i++;
      } else {
        field += c;
        fieldStarted = true;
        i++;
      }
    }
  }

  if (inQuotes) {
    err();
  }

  if (fieldStarted || field.length > 0 || fields.length > 0) {
    fields.push(field);
    records.push(fields);
  }

  return records;
}

// First line: "G V"
const nlIdx = input.indexOf("\n");
let specLine: string;
let rest: string;
if (nlIdx === -1) {
  specLine = input;
  rest = "";
} else {
  specLine = input.slice(0, nlIdx);
  rest = input.slice(nlIdx + 1);
}

const specParts = specLine.split(" ");
if (specParts.length !== 2) {
  err();
}
const [gName, vName] = specParts;
if (gName.length === 0 || vName.length === 0) {
  err();
}

const records = parseCSV(rest);

const filteredRecords: string[][] = [];
for (const rec of records) {
  if (rec.length === 1 && rec[0] === "") {
    continue;
  }
  filteredRecords.push(rec);
}

if (filteredRecords.length === 0) {
  err();
}

const header = filteredRecords[0];
const dataRecords = filteredRecords.slice(1);

const headerSet = new Set<string>();
for (const h of header) {
  if (headerSet.has(h)) {
    err();
  }
  headerSet.add(h);
}

const gIdx = header.indexOf(gName);
const vIdx = header.indexOf(vName);
if (gIdx === -1 || vIdx === -1) {
  err();
}

if (dataRecords.length === 0) {
  Deno.exit(0);
}

const sums = new Map<string, bigint>();

for (const rec of dataRecords) {
  if (rec.length !== header.length) {
    err();
  }
  const gVal = rec[gIdx];
  const vStr = rec[vIdx];

  if (!/^-?\d+$/.test(vStr)) {
    err();
  }
  const vNum = BigInt(vStr);

  const prev = sums.get(gVal);
  if (prev === undefined) {
    sums.set(gVal, vNum);
  } else {
    sums.set(gVal, prev + vNum);
  }
}

const keys = Array.from(sums.keys());
keys.sort((a, b) => {
  const aBytes = new TextEncoder().encode(a);
  const bBytes = new TextEncoder().encode(b);
  const minLen = Math.min(aBytes.length, bBytes.length);
  for (let i = 0; i < minLen; i++) {
    if (aBytes[i] !== bBytes[i]) {
      return aBytes[i] - bBytes[i];
    }
  }
  return aBytes.length - bBytes.length;
});

const outParts: string[] = [];
for (const k of keys) {
  outParts.push(`${k}\t${sums.get(k)!.toString()}`);
}
if (outParts.length > 0) {
  console.log(outParts.join("\n"));
}

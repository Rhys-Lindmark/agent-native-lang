// Sum a numeric CSV column grouped by another column.
// Any invalid input makes the whole program print only "ERR".

const enc = new TextEncoder();

function fail(): never {
  throw new Error("ERR");
}

// Parses CSV text into records of fields. Blank lines are returned as
// single-empty-field records; the caller filters them out.
function parseCsv(text: string): string[][] {
  const records: string[][] = [];
  const n = text.length;
  let i = 0;
  while (i < n) {
    const fields: string[] = [];
    for (;;) {
      if (text[i] === '"') {
        // Quoted field: must start at the beginning of the field.
        i++;
        let value = "";
        let closed = false;
        while (i < n) {
          const c = text[i];
          if (c === '"') {
            if (text[i + 1] === '"') {
              value += '"';
              i += 2;
            } else {
              closed = true;
              i++;
              break;
            }
          } else {
            value += c;
            i++;
          }
        }
        if (!closed) fail();
        // Closing quote must be followed by comma, newline or end of input.
        if (i < n && text[i] !== "," && text[i] !== "\n") fail();
        fields.push(value);
      } else {
        // Unquoted field: a quote anywhere inside it is invalid.
        const start = i;
        while (i < n && text[i] !== "," && text[i] !== "\n") {
          if (text[i] === '"') fail();
          i++;
        }
        fields.push(text.slice(start, i));
      }
      if (i >= n) break;
      if (text[i] === ",") {
        i++;
        continue;
      }
      // Newline ends the record.
      i++;
      break;
    }
    records.push(fields);
  }
  return records;
}

// Compares two strings by their UTF-8 byte sequences.
function byteCompare(a: string, b: string): number {
  const x = enc.encode(a);
  const y = enc.encode(b);
  const m = Math.min(x.length, y.length);
  for (let i = 0; i < m; i++) {
    if (x[i] !== y[i]) return x[i] - y[i];
  }
  return x.length - y.length;
}

function run(input: string): string {
  const nl = input.indexOf("\n");
  const firstLine = nl === -1 ? input : input.slice(0, nl);
  const body = nl === -1 ? "" : input.slice(nl + 1);

  const names = firstLine.split(" ");
  if (names.length !== 2) fail();
  const [g, v] = names;
  if (g === "" || v === "") fail();

  const records = parseCsv(body).filter(
    (r) => !(r.length === 1 && r[0] === ""),
  );
  if (records.length === 0) fail(); // no header record

  const header = records[0];
  if (new Set(header).size !== header.length) fail();
  const gi = header.indexOf(g);
  const vi = header.indexOf(v);
  if (gi < 0 || vi < 0) fail();

  const sums = new Map<string, bigint>();
  for (const rec of records.slice(1)) {
    if (rec.length !== header.length) fail();
    const val = rec[vi];
    if (!/^-?[0-9]+$/.test(val)) fail();
    const key = rec[gi];
    sums.set(key, (sums.get(key) ?? 0n) + BigInt(val));
  }

  const keys = [...sums.keys()].sort(byteCompare);
  return keys.map((k) => `${k}\t${sums.get(k)}\n`).join("");
}

async function readStdin(): Promise<string> {
  const buf = await new Response(Deno.stdin.readable).arrayBuffer();
  return new TextDecoder().decode(buf);
}

async function main(): Promise<void> {
  let out: string;
  try {
    out = run(await readStdin());
  } catch {
    out = "ERR\n";
  }
  const bytes = enc.encode(out);
  let off = 0;
  while (off < bytes.length) {
    off += await Deno.stdout.write(bytes.subarray(off));
  }
}

await main();

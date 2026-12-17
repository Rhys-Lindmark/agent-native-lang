import * as fs from "node:fs";

function parseCSVField(s: string, i: number): { value: string; next: number } | null {
  if (i >= s.length) return { value: "", next: i };
  if (s[i] === '"') {
    let j = i + 1;
    let out = "";
    while (j < s.length) {
      if (s[j] === '"') {
        if (j + 1 < s.length && s[j + 1] === '"') {
          out += '"';
          j += 2;
        } else {
          j++;
          if (j < s.length && s[j] !== "," && s[j] !== "\n") return null;
          return { value: out, next: j };
        }
      } else {
        out += s[j];
        j++;
      }
    }
    return null;
  } else {
    let j = i;
    while (j < s.length && s[j] !== "," && s[j] !== "\n") {
      if (s[j] === '"') return null;
      j++;
    }
    return { value: s.slice(i, j), next: j };
  }
}

function parseRecord(line: string): string[] | null {
  const fields: string[] = [];
  let i = 0;
  for (;;) {
    const r = parseCSVField(line, i);
    if (r === null) return null;
    fields.push(r.value);
    i = r.next;
    if (i >= line.length) break;
    if (line[i] === ",") {
      i++;
      if (i > line.length) return null;
    } else if (line[i] === "\n") {
      break;
    } else {
      return null;
    }
  }
  return fields;
}

function isValidInt(s: string): boolean {
  if (s.length === 0) return false;
  let i = 0;
  if (s[0] === "-") {
    i = 1;
    if (s.length === 1) return false;
  }
  for (; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

function main(): void {
  const input = fs.readFileSync(0, "utf8");

  let pos = 0;
  function readLine(): string | null {
    if (pos >= input.length) return null;
    let idx = input.indexOf("\n", pos);
    if (idx === -1) {
      const line = input.slice(pos);
      pos = input.length;
      return line;
    }
    const line = input.slice(pos, idx);
    pos = idx + 1;
    return line;
  }

  const firstLine = readLine();
  if (firstLine === null) {
    process.stdout.write("ERR\n");
    return;
  }
  const parts = firstLine.split(" ");
  if (parts.length !== 2 || parts[0].length === 0 || parts[1].length === 0) {
    process.stdout.write("ERR\n");
    return;
  }
  const G = parts[0];
  const V = parts[1];

  const headerLine = readLine();
  if (headerLine === null) {
    process.stdout.write("ERR\n");
    return;
  }
  if (headerLine === "") {
    // Header cannot be empty record? An empty line is skipped, but header must exist.
    process.stdout.write("ERR\n");
    return;
  }
  const header = parseRecord(headerLine);
  if (header === null) {
    process.stdout.write("ERR\n");
    return;
  }
  const seen = new Set<string>();
  for (const h of header) {
    if (seen.has(h)) {
      process.stdout.write("ERR\n");
      return;
    }
    seen.add(h);
  }
  const gi = header.indexOf(G);
  const vi = header.indexOf(V);
  if (gi === -1 || vi === -1) {
    process.stdout.write("ERR\n");
    return;
  }

  const sums = new Map<string, bigint>();

  for (;;) {
    const line = readLine();
    if (line === null) break;
    if (line === "") continue;
    const rec = parseRecord(line);
    if (rec === null || rec.length !== header.length) {
      process.stdout.write("ERR\n");
      return;
    }
    if (!isValidInt(rec[vi])) {
      process.stdout.write("ERR\n");
      return;
    }
    const g = rec[gi];
    const v = BigInt(rec[vi]);
    const prev = sums.get(g);
    sums.set(g, prev === undefined ? v : prev + v);
  }

  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    const ba = Buffer.from(a, "utf8");
    const bb = Buffer.from(b, "utf8");
    const len = Math.min(ba.length, bb.length);
    for (let i = 0; i < len; i++) {
      if (ba[i] !== bb[i]) return ba[i] - bb[i];
    }
    return ba.length - bb.length;
  });

  let out = "";
  for (const k of keys) {
    out += k + "\t" + sums.get(k)!.toString() + "\n";
  }
  process.stdout.write(out);
}

main();

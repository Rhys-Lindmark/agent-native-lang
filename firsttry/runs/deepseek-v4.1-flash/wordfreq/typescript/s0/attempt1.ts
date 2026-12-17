import * as fs from "node:fs";

function main(): void {
  const data: Buffer = fs.readFileSync(0);
  const text: string = data.toString("utf8");

  let idx = 0;
  const n = text.length;

  // Read first line for k
  let kStr = "";
  while (idx < n && text[idx] !== "\n" && text[idx] !== "\r") {
    kStr += text[idx];
    idx++;
  }
  // Skip the newline (handle \r\n or \n)
  if (idx < n && text[idx] === "\r") idx++;
  if (idx < n && text[idx] === "\n") idx++;

  let k = 0;
  const trimmed = kStr.trim();
  if (trimmed.length > 0) {
    const parsed = Number(trimmed);
    if (!Number.isFinite(parsed) || !Number.isInteger(parsed) || parsed < 0) {
      process.stdout.write("ERR\n");
      return;
    }
    k = parsed;
  }

  if (k === 0) {
    return;
  }

  const counts = new Map<string, number>();
  let current = "";

  const flush = (): void => {
    if (current.length > 0) {
      const prev = counts.get(current);
      counts.set(current, prev === undefined ? 1 : prev + 1);
      current = "";
    }
  };

  for (let i = idx; i < n; i++) {
    const code = text.charCodeAt(i);
    let ch: string;
    if (code >= 65 && code <= 90) {
      // A-Z -> a-z
      ch = String.fromCharCode(code + 32);
    } else if (code >= 97 && code <= 122) {
      ch = String.fromCharCode(code);
    } else if (code >= 48 && code <= 57) {
      ch = String.fromCharCode(code);
    } else {
      flush();
      continue;
    }
    current += ch;
  }
  flush();

  const entries: Array<[string, number]> = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (a[1] !== b[1]) return b[1] - a[1];
    // ascending byte order
    const ab = Buffer.from(a[0], "utf8");
    const bb = Buffer.from(b[0], "utf8");
    return Buffer.compare(ab, bb);
  });

  const limit = Math.min(k, entries.length);
  let out = "";
  for (let i = 0; i < limit; i++) {
    const e = entries[i]!;
    out += e[0] + " " + e[1] + "\n";
  }
  process.stdout.write(out);
}

try {
  main();
} catch {
  process.stdout.write("ERR\n");
}
process.exitCode = 0;

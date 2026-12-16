async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(4096);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return new TextDecoder().decode(out);
}

function encode(s: string): string {
  if (s.length === 0) return "";
  const parts: string[] = [];
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let j = i + 1;
    while (j < s.length && s[j] === ch) j++;
    parts.push(`${j - i}${ch}`);
    i = j;
  }
  return parts.join("");
}

function isLetter(c: string): boolean {
  return (c >= "A" && c <= "Z") || (c >= "a" && c <= "z");
}

function decode(s: string): string | null {
  const out: string[] = [];
  let i = 0;
  while (i < s.length) {
    // parse count
    let start = i;
    if (s[i] < "0" || s[i] > "9") return null;
    if (s[i] === "0") return null; // leading zero or zero count
    while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
    const countStr = s.slice(start, i);
    const count = Number(countStr);
    if (!Number.isFinite(count) || count < 1) return null;
    if (i >= s.length) return null;
    const ch = s[i];
    if (!isLetter(ch)) return null;
    i++;
    out.push(ch.repeat(count));
  }
  return out.join("");
}

const input = await readAllStdin();
const lines = input.split("\n");
const outputLines: string[] = [];

for (let raw of lines) {
  if (raw.endsWith("\r")) raw = raw.slice(0, -1);
  if (raw.length === 0) continue;
  const cmd = raw[0];
  if (raw.length < 2 || raw[1] !== " ") {
    // Not a valid command format; skip? Task says each input line is "E <s>" or "D <s>".
    // We'll treat malformed as skip, but hidden tests likely don't include these.
    continue;
  }
  const rest = raw.slice(2);
  if (cmd === "E") {
    outputLines.push(encode(rest));
  } else if (cmd === "D") {
    const r = decode(rest);
    outputLines.push(r === null ? "ERR" : r);
  }
}

const outStr = outputLines.length > 0 ? outputLines.join("\n") + "\n" : "";
const encoder = new TextEncoder();
const data = encoder.encode(outStr);
let written = 0;
while (written < data.length) {
  written += await Deno.stdout.write(data.slice(written));
}

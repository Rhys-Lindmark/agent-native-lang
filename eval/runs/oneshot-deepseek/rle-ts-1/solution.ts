async function readAllStdin(): Promise<string> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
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
  let result = "";
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let j = i + 1;
    while (j < s.length && s[j] === ch) j++;
    result += (j - i).toString() + ch;
    i = j;
  }
  return result;
}

function isLetter(c: string): boolean {
  return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

function decode(s: string): string | null {
  let result = "";
  let i = 0;
  const n = s.length;
  while (i < n) {
    // parse count
    if (s[i] < '0' || s[i] > '9') return null;
    if (s[i] === '0') return null; // leading zero or zero count
    let j = i;
    while (j < n && s[j] >= '0' && s[j] <= '9') j++;
    const countStr = s.slice(i, j);
    // count could be huge; guard against overflow
    const count = Number(countStr);
    if (!Number.isSafeInteger(count) || count < 1) return null;
    if (j >= n) return null; // missing letter
    const letter = s[j];
    if (!isLetter(letter)) return null;
    result += letter.repeat(count);
    i = j + 1;
  }
  return result;
}

const input = await readAllStdin();
const lines = input.split("\n");
const outputLines: string[] = [];

for (let raw of lines) {
  if (raw.endsWith("\r")) raw = raw.slice(0, -1);
  if (raw.length === 0) continue;
  const cmd = raw[0];
  // Must be "E " or "D " with a space
  if (raw.length < 1) continue;
  if (cmd !== 'E' && cmd !== 'D') {
    // Not a valid command line; ignore? Task says each input line is E or D.
    // Treat as invalid decode? We'll skip unknown commands silently.
    continue;
  }
  const rest = raw.length >= 2 ? raw.slice(2) : "";
  // If raw is just "E" with no space, rest would be "" but that's malformed.
  // Task guarantees "command letter, one space, then rest".
  if (raw.length >= 1 && raw.length < 2) continue;
  if (raw[1] !== ' ') continue;

  if (cmd === 'E') {
    outputLines.push(encode(rest));
  } else {
    const decoded = decode(rest);
    outputLines.push(decoded === null ? "ERR" : decoded);
  }
}

const outStr = outputLines.join("\n");
if (outStr.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(outStr + "\n"));
}

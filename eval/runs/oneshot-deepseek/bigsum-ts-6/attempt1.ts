// Read integers from stdin (one per line, ignoring blank lines),
// print exact sum and maximum prefix sum (empty prefix included).

const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(65536);

while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
}

const totalLen = chunks.reduce((a, c) => a + c.length, 0);
const data = new Uint8Array(totalLen);
let off = 0;
for (const c of chunks) {
  data.set(c, off);
  off += c.length;
}

const text = decoder.decode(data);

let sum = 0n;
let prefix = 0n;
let maxPrefix = 0n;

for (const rawLine of text.split("\n")) {
  const line = rawLine.trim();
  if (line === "") continue;
  const x = BigInt(line);
  sum += x;
  prefix += x;
  if (prefix > maxPrefix) maxPrefix = prefix;
}

const out = `${sum.toString()}\n${maxPrefix.toString()}\n`;
await Deno.stdout.write(new TextEncoder().encode(out));

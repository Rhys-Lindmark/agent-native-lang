// Read all of stdin, parse k from the first line, then count words.
const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(65536);
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
}

// Concatenate chunks
let totalLen = 0;
for (const c of chunks) totalLen += c.length;
const all = new Uint8Array(totalLen);
let off = 0;
for (const c of chunks) {
  all.set(c, off);
  off += c.length;
}
const text = decoder.decode(all);

// Find first newline (or end of input) to separate k from text
const nlIdx = text.indexOf("\n");
let kLine: string;
let rest: string;
if (nlIdx === -1) {
  kLine = text;
  rest = "";
} else {
  kLine = text.slice(0, nlIdx);
  rest = text.slice(nlIdx + 1);
}
// Strip possible trailing \r on k line
if (kLine.endsWith("\r")) kLine = kLine.slice(0, -1);

const k = parseInt(kLine.trim(), 10);
const limit = Number.isNaN(k) ? 0 : Math.max(0, k);

// Count words
const counts = new Map<string, number>();
const isWordChar = (code: number): boolean =>
  (code >= 97 && code <= 122) || (code >= 48 && code <= 57);

let current = "";
for (let i = 0; i < rest.length; i++) {
  let code = rest.charCodeAt(i);
  // ASCII A-Z -> lowercase
  if (code >= 65 && code <= 90) code += 32;
  if (isWordChar(code)) {
    current += String.fromCharCode(code);
  } else {
    if (current.length > 0) {
      counts.set(current, (counts.get(current) ?? 0) + 1);
      current = "";
    }
  }
}
if (current.length > 0) {
  counts.set(current, (counts.get(current) ?? 0) + 1);
}

// Sort by count desc, then word ascending byte order
const entries = Array.from(counts.entries());
entries.sort((a, b) => {
  if (b[1] !== a[1]) return b[1] - a[1];
  // Compare by byte order (UTF-8). Words are ASCII here, so charCode order == byte order.
  if (a[0] < b[0]) return -1;
  if (a[0] > b[0]) return 1;
  return 0;
});

const out = entries.slice(0, limit).map(([w, c]) => `${w} ${c}`).join("\n");
if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out + "\n"));
}

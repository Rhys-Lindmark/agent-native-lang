const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
for await (const chunk of Deno.stdin.readable) {
  chunks.push(chunk);
}
let totalLen = 0;
for (const c of chunks) totalLen += c.length;
const buf = new Uint8Array(totalLen);
let off = 0;
for (const c of chunks) {
  buf.set(c, off);
  off += c.length;
}
const input = decoder.decode(buf);

const newlineIndex = input.indexOf("\n");
const firstLine = newlineIndex === -1 ? input : input.slice(0, newlineIndex);
const text = newlineIndex === -1 ? "" : input.slice(newlineIndex + 1);

const k = parseInt(firstLine.trim(), 10);

const counts = new Map<string, number>();
let current = "";

function flush(): void {
  if (current.length > 0) {
    counts.set(current, (counts.get(current) ?? 0) + 1);
    current = "";
  }
}

for (let i = 0; i < text.length; i++) {
  const ch = text[i];
  const code = ch.charCodeAt(0);
  if (code >= 65 && code <= 90) {
    current += String.fromCharCode(code + 32);
  } else if ((code >= 97 && code <= 122) || (code >= 48 && code <= 57)) {
    current += ch;
  } else {
    flush();
  }
}
flush();

const entries: [string, number][] = [...counts.entries()];
entries.sort((a, b) => {
  if (b[1] !== a[1]) return b[1] - a[1];
  return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0;
});

const limit = Math.min(k, entries.length);
let out = "";
for (let i = 0; i < limit; i++) {
  out += `${entries[i][0]} ${entries[i][1]}\n`;
}
await Deno.stdout.write(new TextEncoder().encode(out));

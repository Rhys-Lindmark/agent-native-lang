const decoder = new TextDecoder();
const input = decoder.decode(await Deno.stdin.readable ? await new Response(Deno.stdin.readable).arrayBuffer() : new ArrayBuffer(0));

const firstNewline = input.indexOf('\n');
let k: number;
let text: string;

if (firstNewline === -1) {
  k = parseInt(input.trim(), 10);
  text = '';
} else {
  k = parseInt(input.slice(0, firstNewline).trim(), 10);
  text = input.slice(firstNewline + 1);
}

const counts = new Map<string, number>();
let current = '';

for (let i = 0; i < text.length; i++) {
  const c = text.charCodeAt(i);
  let ch: string | null = null;
  if (c >= 97 && c <= 122) {
    ch = text[i];
  } else if (c >= 65 && c <= 90) {
    ch = String.fromCharCode(c + 32);
  } else if (c >= 48 && c <= 57) {
    ch = text[i];
  }

  if (ch !== null) {
    current += ch;
  } else {
    if (current.length > 0) {
      counts.set(current, (counts.get(current) ?? 0) + 1);
      current = '';
    }
  }
}
if (current.length > 0) {
  counts.set(current, (counts.get(current) ?? 0) + 1);
}

const entries = Array.from(counts.entries());
entries.sort((a, b) => {
  if (b[1] !== a[1]) return b[1] - a[1];
  return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0;
});

const limit = Math.min(k, entries.length);
let output = '';
for (let i = 0; i < limit; i++) {
  output += entries[i][0] + ' ' + entries[i][1] + '\n';
}
await Deno.stdout.write(new TextEncoder().encode(output));

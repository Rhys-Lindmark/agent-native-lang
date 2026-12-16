// Read all of stdin as text
const inputText: string = await new Response(Deno.stdin.readable).text();

// Split into first line (k) and the rest (text)
let firstNewline = inputText.indexOf("\n");
let kLine: string;
let text: string;
if (firstNewline === -1) {
  kLine = inputText;
  text = "";
} else {
  kLine = inputText.slice(0, firstNewline);
  text = inputText.slice(firstNewline + 1);
}

// Parse k
const k = parseInt(kLine.trim(), 10);
const kk = Number.isNaN(k) ? 0 : Math.max(0, Math.min(1000, k));

// Count words: maximal runs of [a-z0-9], after converting A-Z to lowercase
const counts = new Map<string, number>();
let current = "";

function flush(): void {
  if (current.length > 0) {
    counts.set(current, (counts.get(current) ?? 0) + 1);
    current = "";
  }
}

for (let i = 0; i < text.length; i++) {
  const code = text.charCodeAt(i);
  let ch = text[i];
  // Convert A-Z to lowercase
  if (code >= 65 && code <= 90) {
    ch = String.fromCharCode(code + 32);
  }
  const isWordChar =
    (ch >= "a" && ch <= "z") || (ch >= "0" && ch <= "9");
  if (isWordChar) {
    current += ch;
  } else {
    flush();
  }
}
flush();

// Sort entries: by count descending, ties by word ascending byte order
const entries = Array.from(counts.entries());
entries.sort((a, b) => {
  if (b[1] !== a[1]) return b[1] - a[1];
  // Compare in byte order (UTF-8). Since words are ASCII [a-z0-9],
  // byte order equals code unit order, but do it explicitly.
  const ba = new TextEncoder().encode(a[0]);
  const bb = new TextEncoder().encode(b[0]);
  const len = Math.min(ba.length, bb.length);
  for (let i = 0; i < len; i++) {
    if (ba[i] !== bb[i]) return ba[i] - bb[i];
  }
  return ba.length - bb.length;
});

// Output up to kk lines
const out: string[] = [];
const limit = Math.min(kk, entries.length);
for (let i = 0; i < limit; i++) {
  out.push(`${entries[i][0]} ${entries[i][1]}`);
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

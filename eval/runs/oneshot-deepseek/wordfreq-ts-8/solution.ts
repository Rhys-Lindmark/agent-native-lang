const raw = await new Response(Deno.stdin.readable).text();

let idx = 0;
while (idx < raw.length && raw[idx] !== "\n") idx++;
const firstLine = raw.slice(0, idx);
const rest = idx < raw.length ? raw.slice(idx + 1) : "";

const k = parseInt(firstLine.trim(), 10) || 0;

const counts = new Map<string, number>();

let word = "";
for (let i = 0; i <= rest.length; i++) {
  const c = i < rest.length ? rest.charCodeAt(i) : -1;
  let isWordChar = false;
  if (c >= 97 && c <= 122) isWordChar = true; // a-z
  else if (c >= 48 && c <= 57) isWordChar = true; // 0-9
  else if (c >= 65 && c <= 90) isWordChar = true; // A-Z

  if (isWordChar) {
    if (c >= 65 && c <= 90) {
      word += String.fromCharCode(c + 32);
    } else {
      word += String.fromCharCode(c);
    }
  } else {
    if (word.length > 0) {
      counts.set(word, (counts.get(word) ?? 0) + 1);
      word = "";
    }
  }
}

const entries = Array.from(counts.entries());
entries.sort((a, b) => {
  if (b[1] !== a[1]) return b[1] - a[1];
  if (a[0] < b[0]) return -1;
  if (a[0] > b[0]) return 1;
  return 0;
});

const limit = Math.min(k, entries.length);
const lines: string[] = [];
for (let i = 0; i < limit; i++) {
  lines.push(`${entries[i][0]} ${entries[i][1]}`);
}

if (lines.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(lines.join("\n") + "\n"));
}

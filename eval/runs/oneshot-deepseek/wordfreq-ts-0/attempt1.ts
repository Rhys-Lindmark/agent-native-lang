const input = await new Response(Deno.stdin.readable).text();

let idx = 0;
const len = input.length;

// Parse k from the first line
while (idx < len && input[idx] !== "\n") {
  idx++;
}
const firstLine = input.slice(0, idx);
if (idx < len) idx++; // skip newline

const k = parseInt(firstLine.trim(), 10) || 0;

// Count words
const counts = new Map<string, number>();
let current = "";

function flush(): void {
  if (current.length > 0) {
    counts.set(current, (counts.get(current) ?? 0) + 1);
    current = "";
  }
}

for (let i = idx; i < len; i++) {
  const c = input.charCodeAt(i);
  let ch: string | null = null;
  if (c >= 97 && c <= 122) {
    // a-z
    ch = input[i];
  } else if (c >= 48 && c <= 57) {
    // 0-9
    ch = input[i];
  } else if (c >= 65 && c <= 90) {
    // A-Z -> lowercase
    ch = String.fromCharCode(c + 32);
  }
  if (ch !== null) {
    current += ch;
  } else {
    flush();
  }
}
flush();

// Sort: count descending, then word ascending (byte order)
const entries = [...counts.entries()];
entries.sort((a, b) => {
  if (b[1] !== a[1]) return b[1] - a[1];
  if (a[0] < b[0]) return -1;
  if (a[0] > b[0]) return 1;
  return 0;
});

const limit = Math.min(k, entries.length);
const out: string[] = [];
for (let i = 0; i < limit; i++) {
  out.push(`${entries[i][0]} ${entries[i][1]}`);
}
if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

const input = await new Response(Deno.stdin.readable).text();
const tokens = input.split(/\s+/).filter((t) => t.length > 0);

if (tokens.length === 0) {
  Deno.exit(0);
}

let idx = 0;
const n = parseInt(tokens[idx++], 10);

type Interval = { a: number; b: number };
const intervals: Interval[] = [];

for (let i = 0; i < n; i++) {
  const a = parseInt(tokens[idx++], 10);
  const b = parseInt(tokens[idx++], 10);
  intervals.push({ a, b });
}

intervals.sort((x, y) => x.a - y.a || x.b - y.b);

const out: string[] = [];
let cur: Interval | null = null;

for (const iv of intervals) {
  if (cur === null) {
    cur = { a: iv.a, b: iv.b };
  } else if (iv.a <= cur.b + 1) {
    if (iv.b > cur.b) cur.b = iv.b;
  } else {
    out.push(`${cur.a} ${cur.b}`);
    cur = { a: iv.a, b: iv.b };
  }
}

if (cur !== null) {
  out.push(`${cur.a} ${cur.b}`);
}

if (out.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

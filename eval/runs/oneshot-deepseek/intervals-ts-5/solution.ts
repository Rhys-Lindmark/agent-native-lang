import { readAll } from "https://deno.land/std/io/read_all.ts";

const input = new TextDecoder().decode(await readAll(Deno.stdin));
const tokens = input.split(/\s+/).filter((t) => t.length > 0);

let idx = 0;
const n = Number(tokens[idx++]);

if (n === 0) {
  Deno.exit(0);
}

const intervals: [number, number][] = [];
for (let i = 0; i < n; i++) {
  const a = Number(tokens[idx++]);
  const b = Number(tokens[idx++]);
  intervals.push([a, b]);
}

intervals.sort((x, y) => x[0] - y[0] || x[1] - y[1]);

const merged: [number, number][] = [];
for (const [a, b] of intervals) {
  if (merged.length === 0) {
    merged.push([a, b]);
  } else {
    const last = merged[merged.length - 1];
    if (a <= last[1] + 1) {
      if (b > last[1]) last[1] = b;
    } else {
      merged.push([a, b]);
    }
  }
}

const out = merged.map(([a, b]) => `${a} ${b}`).join("\n");
if (out.length > 0) {
  Deno.stdout.writeSync(new TextEncoder().encode(out + "\n"));
}

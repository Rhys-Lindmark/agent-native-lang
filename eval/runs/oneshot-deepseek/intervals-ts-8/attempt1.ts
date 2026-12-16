// Merge closed integer intervals that overlap or are adjacent.
// Reads from stdin, writes to stdout.

function main(): void {
  const input: string = Deno.readTextFileSync("/dev/stdin").trim();
  if (input.length === 0) return;

  const tokens: string[] = input.split(/\s+/);
  let idx = 0;
  const n: number = parseInt(tokens[idx++], 10);

  if (n === 0) return;

  const intervals: Array<[number, number]> = [];
  for (let i = 0; i < n; i++) {
    const a: number = parseInt(tokens[idx++], 10);
    const b: number = parseInt(tokens[idx++], 10);
    intervals.push([a, b]);
  }

  intervals.sort((x, y) => (x[0] !== y[0] ? x[0] - y[0] : x[1] - y[1]));

  const merged: Array<[number, number]> = [];
  for (const [a, b] of intervals) {
    if (merged.length === 0) {
      merged.push([a, b]);
      continue;
    }
    const last = merged[merged.length - 1];
    // Overlap or adjacent: next start <= last end + 1
    if (a <= last[1] + 1) {
      if (b > last[1]) last[1] = b;
    } else {
      merged.push([a, b]);
    }
  }

  const out: string[] = merged.map(([a, b]) => `${a} ${b}`);
  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + (out.length > 0 ? "\n" : "")));
}

main();

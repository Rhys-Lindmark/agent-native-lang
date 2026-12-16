type Interval = { start: number; end: number };

function mergeIntervals(intervals: Interval[]): Interval[] {
  if (intervals.length === 0) return [];
  intervals.sort((x, y) => x.start - y.start || x.end - y.end);
  const merged: Interval[] = [];
  let current = { start: intervals[0].start, end: intervals[0].end };
  for (let i = 1; i < intervals.length; i++) {
    const next = intervals[i];
    if (next.start <= current.end + 1) {
      if (next.end > current.end) current.end = next.end;
    } else {
      merged.push(current);
      current = { start: next.start, end: next.end };
    }
  }
  merged.push(current);
  return merged;
}

async function readAllStdin(): Promise<string> {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  return decoder.decode(all);
}

function main(input: string): string {
  const tokens = input.split(/\s+/).filter((t) => t.length > 0);
  if (tokens.length === 0) return "";
  let idx = 0;
  const n = parseInt(tokens[idx++], 10);
  const intervals: Interval[] = [];
  for (let i = 0; i < n; i++) {
    const a = parseInt(tokens[idx++], 10);
    const b = parseInt(tokens[idx++], 10);
    intervals.push({ start: a, end: b });
  }
  const merged = mergeIntervals(intervals);
  return merged.map((iv) => `${iv.start} ${iv.end}`).join("\n");
}

const input = await readAllStdin();
const output = main(input);
if (output.length > 0) {
  await Deno.stdout.write(new TextEncoder().encode(output + "\n"));
}

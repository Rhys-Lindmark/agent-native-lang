// Read all of stdin
const input = await new Response(Deno.stdin.readable).text();

const lines = input.trim().split(/\r?\n/).filter((l) => l.trim() !== "");

if (lines.length === 0) {
  Deno.exit(0);
}

const n = parseInt(lines[0]!.trim(), 10);

if (n === 0) {
  Deno.exit(0);
}

interface Interval {
  start: number;
  end: number;
}

const intervals: Interval[] = [];

for (let i = 0; i < n; i++) {
  const line = lines[i + 1];
  if (line === undefined) break;
  const parts = line.trim().split(/\s+/);
  const a = parseInt(parts[0]!, 10);
  const b = parseInt(parts[1]!, 10);
  intervals.push({ start: a, end: b });
}

// Sort by start, then by end
intervals.sort((x, y) => {
  if (x.start !== y.start) return x.start - y.start;
  return x.end - y.end;
});

const merged: Interval[] = [];

for (const interval of intervals) {
  const last = merged[merged.length - 1];
  if (last !== undefined && interval.start <= last.end + 1) {
    // Overlap or adjacent
    if (interval.end > last.end) {
      last.end = interval.end;
    }
  } else {
    merged.push({ start: interval.start, end: interval.end });
  }
}

const out = merged.map((iv) => `${iv.start} ${iv.end}`).join("\n");
if (out.length > 0) {
  console.log(out);
}

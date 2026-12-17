import * as fs from "node:fs";

function main(): void {
  let input: string;
  try {
    input = fs.readFileSync(0, "utf8");
  } catch {
    console.log("ERR");
    process.exit(0);
  }

  const tokens = input.split(/\s+/).filter((t) => t.length > 0);
  let idx = 0;

  const nStr = tokens[idx++];
  if (nStr === undefined) {
    // No input at all: treat as n = 0
    process.exit(0);
  }

  const n = Number(nStr);
  if (!Number.isInteger(n) || n < 0 || n > 100000) {
    console.log("ERR");
    process.exit(0);
  }

  const intervals: Array<[number, number]> = [];
  for (let i = 0; i < n; i++) {
    const aStr = tokens[idx++];
    const bStr = tokens[idx++];
    if (aStr === undefined || bStr === undefined) {
      console.log("ERR");
      process.exit(0);
    }
    const a = Number(aStr);
    const b = Number(bStr);
    if (!Number.isInteger(a) || !Number.isInteger(b) || a > b) {
      console.log("ERR");
      process.exit(0);
    }
    intervals.push([a, b]);
  }

  if (n === 0) {
    process.exit(0);
  }

  intervals.sort((x, y) => (x[0] - y[0]) || (x[1] - y[1]));

  const out: string[] = [];
  let curStart = intervals[0]![0];
  let curEnd = intervals[0]![1];

  for (let i = 1; i < intervals.length; i++) {
    const [s, e] = intervals[i]!;
    // Merge if overlapping or adjacent on integers: s <= curEnd + 1
    // Guard curEnd + 1 against overflow is unnecessary for 32-bit ints.
    if (s <= curEnd + 1) {
      if (e > curEnd) curEnd = e;
    } else {
      out.push(`${curStart} ${curEnd}`);
      curStart = s;
      curEnd = e;
    }
  }
  out.push(`${curStart} ${curEnd}`);

  process.stdout.write(out.join("\n") + "\n");
  process.exit(0);
}

main();

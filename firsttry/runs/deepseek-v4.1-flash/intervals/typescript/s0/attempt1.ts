import * as fs from "node:fs";

function main(): void {
  const data = fs.readFileSync(0, "utf8");
  const tokens = data.split(/\s+/).filter((t) => t.length > 0);
  let idx = 0;
  const nStr = tokens[idx++];
  if (nStr === undefined) {
    return;
  }
  const n = Number(nStr);
  if (!Number.isFinite(n) || n < 0) {
    process.stdout.write("ERR\n");
    return;
  }
  const intervals: Array<[number, number]> = [];
  for (let i = 0; i < n; i++) {
    const aStr = tokens[idx++];
    const bStr = tokens[idx++];
    if (aStr === undefined || bStr === undefined) {
      process.stdout.write("ERR\n");
      return;
    }
    const a = Number(aStr);
    const b = Number(bStr);
    if (!Number.isFinite(a) || !Number.isFinite(b) || a > b) {
      process.stdout.write("ERR\n");
      return;
    }
    intervals.push([a, b]);
  }
  intervals.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  const out: string[] = [];
  let i = 0;
  while (i < intervals.length) {
    const cur = intervals[i]!;
    let start = cur[0];
    let end = cur[1];
    i++;
    while (i < intervals.length) {
      const nxt = intervals[i]!;
      if (nxt[0] <= end + 1) {
        if (nxt[1] > end) {
          end = nxt[1];
        }
        i++;
      } else {
        break;
      }
    }
    out.push(`${start} ${end}`);
  }
  if (out.length > 0) {
    process.stdout.write(out.join("\n") + "\n");
  }
}

main();

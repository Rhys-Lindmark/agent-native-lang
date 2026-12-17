import * as readline from "readline";

const MIN_YEAR = 1;
const MAX_YEAR = 9999;

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  const d = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (m === 2 && isLeap(y)) return 29;
  return d[m - 1];
}

function parseDate(s: string): { y: number; m: number; d: number } | null {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
  const y = parseInt(s.slice(0, 4), 10);
  const m = parseInt(s.slice(5, 7), 10);
  const d = parseInt(s.slice(8, 10), 10);
  if (y < MIN_YEAR || y > MAX_YEAR) return null;
  if (m < 1 || m > 12) return null;
  if (d < 1 || d > daysInMonth(y, m)) return null;
  return { y, m, d };
}

// Days since 0001-01-01 (proleptic Gregorian). Returns -1 for out-of-range.
function toDays(y: number, m: number, d: number): number {
  // days from year 1 to y-1
  let total = 0;
  const yp = y - 1;
  total += yp * 365;
  total += Math.floor(yp / 4);
  total -= Math.floor(yp / 100);
  total += Math.floor(yp / 400);
  for (let i = 1; i < m; i++) total += daysInMonth(y, i);
  total += d - 1;
  return total;
}

function fromDays(n: number): { y: number; m: number; d: number } | null {
  // binary search year
  let lo = MIN_YEAR, hi = MAX_YEAR;
  while (lo < hi) {
    const mid = Math.floor((lo + hi + 1) / 2);
    if (toDays(mid, 1, 1) <= n) lo = mid;
    else hi = mid - 1;
  }
  const y = lo;
  let rem = n - toDays(y, 1, 1);
  let m = 1;
  while (true) {
    const dim = daysInMonth(y, m);
    if (rem < dim) break;
    rem -= dim;
    m++;
  }
  const d = rem + 1;
  if (y < MIN_YEAR || y > MAX_YEAR) return null;
  return { y, m, d };
}

function fmt(dt: { y: number; m: number; d: number }): string {
  const p = (x: number, n: number) => x.toString().padStart(n, "0");
  return `${p(dt.y, 4)}-${p(dt.m, 2)}-${p(dt.d, 2)}`;
}

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function weekdayName(y: number, m: number, d: number): string {
  // 0001-01-01 is Monday (proleptic Gregorian).
  const n = toDays(y, m, d);
  return WEEKDAYS[((n % 7) + 7) % 7];
}

function processLine(line: string): string {
  // tokens separated by single spaces
  const parts = line.split(" ");
  if (parts.length === 3) {
    const [a, op, b] = parts;
    if (op === "+") {
      const dt = parseDate(a);
      if (!dt) return "ERR";
      if (!/^-?\d+$/.test(b)) return "ERR";
      const n = parseInt(b, 10);
      const total = toDays(dt.y, dt.m, dt.d) + n;
      const res = fromDays(total);
      if (!res) return "ERR";
      return fmt(res);
    } else if (op === "-") {
      const d1 = parseDate(a);
      const d2 = parseDate(b);
      if (!d1 || !d2) return "ERR";
      return String(toDays(d1.y, d1.m, d1.d) - toDays(d2.y, d2.m, d2.d));
    }
    return "ERR";
  } else if (parts.length === 2) {
    const [kw, a] = parts;
    if (kw === "weekday") {
      const dt = parseDate(a);
      if (!dt) return "ERR";
      return weekdayName(dt.y, dt.m, dt.d);
    }
    return "ERR";
  }
  return "ERR";
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });
const out: string[] = [];
rl.on("line", (line: string) => {
  if (line.trim() === "") return;
  out.push(processLine(line));
});
rl.on("close", () => {
  process.stdout.write(out.join("\n") + (out.length ? "\n" : ""));
});

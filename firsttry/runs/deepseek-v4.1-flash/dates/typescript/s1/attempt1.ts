import * as readline from "readline";

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  const d = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (m === 2 && isLeap(y)) return 29;
  return d[m - 1];
}

function validDate(y: number, m: number, d: number): boolean {
  if (y < 1 || y > 9999) return false;
  if (m < 1 || m > 12) return false;
  if (d < 1 || d > daysInMonth(y, m)) return false;
  return true;
}

// Days since 0001-01-01 (proleptic Gregorian)
function toDays(y: number, m: number, d: number): number {
  // days from year 1 to year y-1
  const y1 = y - 1;
  let days = y1 * 365 + Math.floor(y1 / 4) - Math.floor(y1 / 100) + Math.floor(y1 / 400);
  for (let mm = 1; mm < m; mm++) {
    days += daysInMonth(y, mm);
  }
  days += d - 1;
  return days;
}

function fromDays(total: number): { y: number; m: number; d: number } | null {
  if (total < 0) return null;
  // find year
  // 400-year cycle = 146097 days
  const cycles = Math.floor(total / 146097);
  let rem = total - cycles * 146097;
  let y = cycles * 400 + 1;
  // advance years
  while (true) {
    const yd = isLeap(y) ? 366 : 365;
    if (rem < yd) break;
    rem -= yd;
    y++;
  }
  let m = 1;
  while (true) {
    const md = daysInMonth(y, m);
    if (rem < md) break;
    rem -= md;
    m++;
  }
  const d = rem + 1;
  if (y > 9999) return null;
  return { y, m, d };
}

function formatDate(y: number, m: number, d: number): string {
  return String(y).padStart(4, "0") + "-" + String(m).padStart(2, "0") + "-" + String(d).padStart(2, "0");
}

const DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;
const INT_RE = /^-?\d+$/;

function parseDate(s: string): { y: number; m: number; d: number } | null {
  const m = DATE_RE.exec(s);
  if (!m) return null;
  const y = parseInt(m[1], 10);
  const mo = parseInt(m[2], 10);
  const d = parseInt(m[3], 10);
  if (!validDate(y, mo, d)) return null;
  return { y, m: mo, d };
}

function processLine(line: string): string {
  const parts = line.split(" ");
  if (parts.length === 3) {
    const [a, op, b] = parts;
    if (op === "+") {
      const dt = parseDate(a);
      if (!dt) return "ERR";
      if (!INT_RE.test(b)) return "ERR";
      const n = parseInt(b, 10);
      if (!Number.isSafeInteger(n)) return "ERR";
      const total = toDays(dt.y, dt.m, dt.d) + n;
      const res = fromDays(total);
      if (!res) return "ERR";
      return formatDate(res.y, res.m, res.d);
    } else if (op === "-") {
      const d1 = parseDate(a);
      const d2 = parseDate(b);
      if (!d1 || !d2) return "ERR";
      const diff = toDays(d1.y, d1.m, d1.d) - toDays(d2.y, d2.m, d2.d);
      return String(diff);
    } else {
      return "ERR";
    }
  } else if (parts.length === 2) {
    const [kw, a] = parts;
    if (kw !== "weekday") return "ERR";
    const dt = parseDate(a);
    if (!dt) return "ERR";
    // 0001-01-01 is a Monday
    const total = toDays(dt.y, dt.m, dt.d);
    const names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    return names[total % 7];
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
  process.stdout.write(out.join("\n") + (out.length > 0 ? "\n" : ""));
});

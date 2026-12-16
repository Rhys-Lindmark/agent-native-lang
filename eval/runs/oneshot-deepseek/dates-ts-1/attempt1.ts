const MIN_DAY = 1; // 0001-01-01
const MAX_DAY = 3652059; // 9999-12-31

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  if (m === 2) return isLeap(y) ? 29 : 28;
  if (m === 4 || m === 6 || m === 9 || m === 11) return 30;
  return 31;
}

function daysBeforeYear(y: number): number {
  const y1 = y - 1;
  return y1 * 365 + Math.floor(y1 / 4) - Math.floor(y1 / 100) + Math.floor(y1 / 400);
}

function toDayNumber(y: number, m: number, d: number): number {
  let n = daysBeforeYear(y);
  for (let i = 1; i < m; i++) n += daysInMonth(y, i);
  return n + d;
}

function fromDayNumber(n: number): [number, number, number] {
  // Find year
  let lo = 1, hi = 9999;
  while (lo < hi) {
    const mid = Math.floor((lo + hi + 1) / 2);
    if (daysBeforeYear(mid) < n) lo = mid;
    else hi = mid - 1;
  }
  let y = lo;
  if (daysBeforeYear(y) >= n) y--;
  let rem = n - daysBeforeYear(y);
  let m = 1;
  while (rem > daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  return [y, m, rem];
}

function parseDate(s: string): [number, number, number] | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!m) return null;
  const y = parseInt(m[1], 10);
  const mo = parseInt(m[2], 10);
  const d = parseInt(m[3], 10);
  if (y < 1 || y > 9999) return null;
  if (mo < 1 || mo > 12) return null;
  if (d < 1 || d > daysInMonth(y, mo)) return null;
  return [y, mo, d];
}

function formatDate(y: number, m: number, d: number): string {
  return String(y).padStart(4, "0") + "-" + String(m).padStart(2, "0") + "-" + String(d).padStart(2, "0");
}

function parseInteger(s: string): number | null {
  if (!/^-?\d+$/.test(s)) return null;
  const v = parseInt(s, 10);
  if (!Number.isSafeInteger(v)) return null;
  return v;
}

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function weekdayName(y: number, m: number, d: number): string {
  // 0001-01-01 is a Monday (proleptic Gregorian)
  const n = toDayNumber(y, m, d);
  return WEEKDAYS[(n - 1) % 7];
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 3 && tokens[1] === "+") {
    const date = parseDate(tokens[0]);
    const n = parseInteger(tokens[2]);
    if (!date || n === null) return "ERR";
    const dn = toDayNumber(date[0], date[1], date[2]) + n;
    if (dn < MIN_DAY || dn > MAX_DAY) return "ERR";
    const [y, m, d] = fromDayNumber(dn);
    return formatDate(y, m, d);
  }
  if (tokens.length === 3 && tokens[1] === "-") {
    const d1 = parseDate(tokens[0]);
    const d2 = parseDate(tokens[2]);
    if (!d1 || !d2) return "ERR";
    const n1 = toDayNumber(d1[0], d1[1], d1[2]);
    const n2 = toDayNumber(d2[0], d2[1], d2[2]);
    return String(n1 - n2);
  }
  if (tokens.length === 2 && tokens[0] === "weekday") {
    const date = parseDate(tokens[1]);
    if (!date) return "ERR";
    return weekdayName(date[0], date[1], date[2]);
  }
  return "ERR";
}

const input = await new Response(Deno.stdin.readable).text();
const lines = input.split("\n");
const out: string[] = [];
for (const raw of lines) {
  const line = raw.replace(/\r$/, "");
  if (line.trim() === "") continue;
  out.push(processLine(line));
}
await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length ? "\n" : "")));

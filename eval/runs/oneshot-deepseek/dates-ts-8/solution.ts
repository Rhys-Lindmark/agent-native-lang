const MIN_YEAR = 1;
const MAX_YEAR = 9999;

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

const MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function daysInMonth(y: number, m: number): number {
  if (m === 2 && isLeap(y)) return 29;
  return MONTH_DAYS[m - 1];
}

// Days from 0001-01-01 to given date (0-indexed day count)
function toDayNumber(y: number, m: number, d: number): number {
  // days before year y
  let days = 0;
  const yp = y - 1;
  days += yp * 365;
  days += Math.floor(yp / 4) - Math.floor(yp / 100) + Math.floor(yp / 400);
  for (let i = 1; i < m; i++) {
    days += daysInMonth(y, i);
  }
  days += d - 1;
  return days;
}

function fromDayNumber(n: number): { y: number; m: number; d: number } | null {
  if (n < 0) return null;
  // Find year
  // Approximate
  let y = Math.floor(n / 365.2425) + 1;
  if (y < 1) y = 1;
  // adjust
  let dayStart = toDayNumber(y, 1, 1);
  while (dayStart > n) {
    y--;
    dayStart = toDayNumber(y, 1, 1);
  }
  while (true) {
    const next = toDayNumber(y + 1, 1, 1);
    if (next <= n) {
      y++;
      dayStart = next;
    } else break;
  }
  if (y > MAX_YEAR) return null;
  let rem = n - dayStart;
  let m = 1;
  while (true) {
    const dim = daysInMonth(y, m);
    if (rem < dim) break;
    rem -= dim;
    m++;
  }
  return { y, m, d: rem + 1 };
}

function parseDate(s: string): { y: number; m: number; d: number } | null {
  const re = /^(\d{4})-(\d{2})-(\d{2})$/;
  const match = re.exec(s);
  if (!match) return null;
  const y = parseInt(match[1], 10);
  const m = parseInt(match[2], 10);
  const d = parseInt(match[3], 10);
  if (y < MIN_YEAR || y > MAX_YEAR) return null;
  if (m < 1 || m > 12) return null;
  if (d < 1 || d > daysInMonth(y, m)) return null;
  return { y, m, d };
}

function formatDate(y: number, m: number, d: number): string {
  return `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}

function validInt(s: string): number | null {
  if (!/^-?\d+$/.test(s)) return null;
  const n = parseInt(s, 10);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function processLine(line: string): string {
  // Try "D + N" or "D - D2" or "weekday D"
  const parts = line.split(" ");
  if (parts.length === 3 && parts[1] === "+") {
    const date = parseDate(parts[0]);
    if (!date) return "ERR";
    const n = validInt(parts[2]);
    if (n === null) return "ERR";
    const dn = toDayNumber(date.y, date.m, date.d) + n;
    const res = fromDayNumber(dn);
    if (!res) return "ERR";
    if (res.y < MIN_YEAR || res.y > MAX_YEAR) return "ERR";
    return formatDate(res.y, res.m, res.d);
  }
  if (parts.length === 3 && parts[1] === "-") {
    const d1 = parseDate(parts[0]);
    const d2 = parseDate(parts[2]);
    if (!d1 || !d2) return "ERR";
    const n1 = toDayNumber(d1.y, d1.m, d1.d);
    const n2 = toDayNumber(d2.y, d2.m, d2.d);
    return String(n1 - n2);
  }
  if (parts.length === 2 && parts[0] === "weekday") {
    const date = parseDate(parts[1]);
    if (!date) return "ERR";
    const dn = toDayNumber(date.y, date.m, date.d);
    // 0001-01-01 is a Monday
    const idx = ((dn % 7) + 7) % 7;
    return WEEKDAYS[idx];
  }
  return "ERR";
}

async function main() {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let leftover = "";
  const outParts: string[] = [];
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n));
    const lines = leftover.split("\n");
    leftover = lines.pop()!;
    for (const line of lines) {
      const trimmed = line.replace(/\r$/, "");
      if (trimmed.trim() === "") continue;
      outParts.push(processLine(trimmed));
    }
  }
  if (leftover.trim() !== "") {
    const trimmed = leftover.replace(/\r$/, "");
    if (trimmed.trim() !== "") outParts.push(processLine(trimmed));
  }
  const encoder = new TextEncoder();
  const out = outParts.length > 0 ? outParts.join("\n") + "\n" : "";
  await Deno.stdout.write(encoder.encode(out));
}

main();

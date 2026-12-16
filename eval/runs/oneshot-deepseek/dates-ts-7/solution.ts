const DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  if (m === 2 && isLeap(y)) return 29;
  return DAYS_IN_MONTH[m - 1];
}

function isValidDate(y: number, m: number, d: number): boolean {
  if (y < 1 || y > 9999) return false;
  if (m < 1 || m > 12) return false;
  if (d < 1 || d > daysInMonth(y, m)) return false;
  return true;
}

// Days since 0001-01-01 (which is day 1 in this scheme; we'll use "serial" = days since 0001-01-01, 0-based)
function toSerial(y: number, m: number, d: number): number {
  let days = 0;
  // days in years before y
  const y1 = y - 1;
  days += y1 * 365 + Math.floor(y1 / 4) - Math.floor(y1 / 100) + Math.floor(y1 / 400);
  for (let mm = 1; mm < m; mm++) {
    days += daysInMonth(y, mm);
  }
  days += d - 1;
  return days;
}

function fromSerial(s: number): { y: number; m: number; d: number } {
  // find year
  let y = 1;
  // estimate
  let yearDays = 365;
  // binary search year
  let lo = 1, hi = 9999;
  while (lo < hi) {
    const mid = Math.floor((lo + hi + 1) / 2);
    if (toSerial(mid, 1, 1) <= s) lo = mid;
    else hi = mid - 1;
  }
  y = lo;
  let rem = s - toSerial(y, 1, 1);
  let m = 1;
  while (rem >= daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  const d = rem + 1;
  return { y, m, d };
}

function parseDate(s: string): { y: number; m: number; d: number } | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!match) return null;
  const y = parseInt(match[1], 10);
  const m = parseInt(match[2], 10);
  const d = parseInt(match[3], 10);
  if (!isValidDate(y, m, d)) return null;
  return { y, m, d };
}

function parseIntStrict(s: string): number | null {
  if (!/^-?\d+$/.test(s)) return null;
  const n = parseInt(s, 10);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

function formatDate(y: number, m: number, d: number): string {
  return `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}

const MIN_SERIAL = toSerial(1, 1, 1);
const MAX_SERIAL = toSerial(9999, 12, 31);

function processLine(line: string): string {
  const tokens = line.split(" ");
  // Check no empty tokens (single space separation)
  if (tokens.some((t) => t === "")) return "ERR";

  if (tokens[0] === "weekday") {
    if (tokens.length !== 2) return "ERR";
    const date = parseDate(tokens[1]);
    if (!date) return "ERR";
    const serial = toSerial(date.y, date.m, date.d);
    // 0001-01-01 is Monday
    const idx = serial % 7;
    return WEEKDAYS[idx];
  }

  if (tokens.length !== 3) return "ERR";
  const d1 = parseDate(tokens[0]);
  if (!d1) return "ERR";
  const op = tokens[1];

  if (op === "+") {
    const n = parseIntStrict(tokens[2]);
    if (n === null) return "ERR";
    const serial = toSerial(d1.y, d1.m, d1.d) + n;
    if (serial < MIN_SERIAL || serial > MAX_SERIAL) return "ERR";
    const r = fromSerial(serial);
    return formatDate(r.y, r.m, r.d);
  } else if (op === "-") {
    const d2 = parseDate(tokens[2]);
    if (!d2) return "ERR";
    const diff = toSerial(d1.y, d1.m, d1.d) - toSerial(d2.y, d2.m, d2.d);
    return String(diff);
  }
  return "ERR";
}

const decoder = new TextDecoder();
const encoder = new TextEncoder();
const buf = new Uint8Array(4096);
let input = "";
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  input += decoder.decode(buf.subarray(0, n), { stream: true });
}
input += decoder.decode();

const lines = input.split("\n");
const out: string[] = [];
for (const rawLine of lines) {
  const line = rawLine.endsWith("\r") ? rawLine.slice(0, -1) : rawLine;
  if (line.trim() === "") continue;
  out.push(processLine(line));
}
await Deno.stdout.write(encoder.encode(out.join("\n") + (out.length ? "\n" : "")));

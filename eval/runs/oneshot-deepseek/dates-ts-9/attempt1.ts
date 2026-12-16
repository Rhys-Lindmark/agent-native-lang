const DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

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

function toOrdinal(y: number, m: number, d: number): number {
  let days = 0;
  const y0 = y - 1;
  days += y0 * 365;
  days += Math.floor(y0 / 4) - Math.floor(y0 / 100) + Math.floor(y0 / 400);
  for (let mm = 1; mm < m; mm++) {
    days += daysInMonth(y, mm);
  }
  days += d - 1;
  return days;
}

function fromOrdinal(ord: number): [number, number, number] | null {
  if (ord < 0) return null;
  const maxOrd = toOrdinal(9999, 12, 31);
  if (ord > maxOrd) return null;
  let lo = 1, hi = 9999;
  while (lo < hi) {
    const mid = Math.floor((lo + hi + 1) / 2);
    if (toOrdinal(mid, 1, 1) <= ord) lo = mid;
    else hi = mid - 1;
  }
  const y = lo;
  let rem = ord - toOrdinal(y, 1, 1);
  let m = 1;
  while (rem >= daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  const d = rem + 1;
  return [y, m, d];
}

function parseDate(s: string): [number, number, number] | null {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
  const y = parseInt(s.slice(0, 4), 10);
  const m = parseInt(s.slice(5, 7), 10);
  const d = parseInt(s.slice(8, 10), 10);
  if (!isValidDate(y, m, d)) return null;
  return [y, m, d];
}

function formatDate(y: number, m: number, d: number): string {
  const ys = y.toString().padStart(4, "0");
  const ms = m.toString().padStart(2, "0");
  const ds = d.toString().padStart(2, "0");
  return `${ys}-${ms}-${ds}`;
}

function parseInteger(s: string): number | null {
  if (!/^-?\d+$/.test(s)) return null;
  const n = parseInt(s, 10);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function weekdayName(y: number, m: number, d: number): string {
  const ord = toOrdinal(y, m, d);
  return WEEKDAYS[ord % 7];
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 0 || line === "") return "ERR";

  if (tokens[0] === "weekday") {
    if (tokens.length !== 2) return "ERR";
    const d = parseDate(tokens[1]);
    if (!d) return "ERR";
    return weekdayName(d[0], d[1], d[2]);
  }

  if (tokens.length !== 3) return "ERR";
  const left = parseDate(tokens[0]);
  if (!left) return "ERR";
  const op = tokens[1];

  if (op === "+") {
    const n = parseInteger(tokens[2]);
    if (n === null) return "ERR";
    const ord = toOrdinal(left[0], left[1], left[2]);
    const res = fromOrdinal(ord + n);
    if (!res) return "ERR";
    return formatDate(res[0], res[1], res[2]);
  }

  if (op === "-") {
    const right = parseDate(tokens[2]);
    if (!right) return "ERR";
    const o1 = toOrdinal(left[0], left[1], left[2]);
    const o2 = toOrdinal(right[0], right[1], right[2]);
    return (o1 - o2).toString();
  }

  return "ERR";
}

const decoder = new TextDecoder();
let input = "";
const buf = new Uint8Array(65536);
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  input += decoder.decode(buf.subarray(0, n), { stream: true });
}
input += decoder.decode();

const outLines: string[] = [];
for (const rawLine of input.split("\n")) {
  const line = rawLine.replace(/\r$/, "");
  if (line.trim() === "") continue;
  outLines.push(processLine(line));
}

const encoder = new TextEncoder();
await Deno.stdout.write(encoder.encode(outLines.join("\n") + (outLines.length > 0 ? "\n" : "")));

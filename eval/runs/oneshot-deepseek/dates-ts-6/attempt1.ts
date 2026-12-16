const MIN_YEAR = 1;
const MAX_YEAR = 9999;

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

const MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function daysInMonth(y: number, m: number): number {
  if (m === 2) return isLeap(y) ? 29 : 28;
  return MONTH_DAYS[m - 1];
}

function validDate(y: number, m: number, d: number): boolean {
  if (y < MIN_YEAR || y > MAX_YEAR) return false;
  if (m < 1 || m > 12) return false;
  if (d < 1 || d > daysInMonth(y, m)) return false;
  return true;
}

// Days since 0001-01-01 (which is day 0).
function toSerial(y: number, m: number, d: number): number {
  // Days before year y: count from year 1.
  const y1 = y - 1;
  let days = y1 * 365 + Math.floor(y1 / 4) - Math.floor(y1 / 100) + Math.floor(y1 / 400);
  for (let i = 1; i < m; i++) days += daysInMonth(y, i);
  days += d - 1;
  return days;
}

function fromSerial(s: number): [number, number, number] | null {
  if (s < 0) return null;
  // Estimate year
  let y = Math.floor(s / 365.2425) + 1;
  if (y < 1) y = 1;
  while (y > 1 && toSerial(y, 1, 1) > s) y--;
  while (toSerial(y + 1, 1, 1) <= s && y < MAX_YEAR) y++;
  if (y > MAX_YEAR) return null;
  let rem = s - toSerial(y, 1, 1);
  let m = 1;
  while (rem >= daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  const d = rem + 1;
  return [y, m, d];
}

function parseDate(tok: string): [number, number, number] | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(tok);
  if (!m) return null;
  const y = parseInt(m[1], 10);
  const mo = parseInt(m[2], 10);
  const d = parseInt(m[3], 10);
  if (!validDate(y, mo, d)) return null;
  return [y, mo, d];
}

function formatDate(y: number, m: number, d: number): string {
  return `${y.toString().padStart(4, "0")}-${m.toString().padStart(2, "0")}-${d.toString().padStart(2, "0")}`;
}

function parseInteger(tok: string): number | null {
  if (!/^-?\d+$/.test(tok)) return null;
  const n = Number(tok);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

function weekdayName(serial: number): string {
  // 0001-01-01 is Monday.
  const names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  return names[serial % 7];
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.some((t) => t === "")) return "ERR";

  if (tokens[0] === "weekday") {
    if (tokens.length !== 2) return "ERR";
    const d = parseDate(tokens[1]);
    if (!d) return "ERR";
    return weekdayName(toSerial(d[0], d[1], d[2]));
  }

  if (tokens.length !== 3) return "ERR";
  const op = tokens[1];
  const d1 = parseDate(tokens[0]);
  if (!d1) return "ERR";

  if (op === "+") {
    const n = parseInteger(tokens[2]);
    if (n === null) return "ERR";
    const s = toSerial(d1[0], d1[1], d1[2]) + n;
    const r = fromSerial(s);
    if (!r) return "ERR";
    return formatDate(r[0], r[1], r[2]);
  } else if (op === "-") {
    const d2 = parseDate(tokens[2]);
    if (!d2) return "ERR";
    const diff = toSerial(d1[0], d1[1], d1[2]) - toSerial(d2[0], d2[1], d2[2]);
    return diff.toString();
  }
  return "ERR";
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let leftover = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) >= 0) {
      const line = leftover.slice(0, idx).replace(/\r$/, "");
      leftover = leftover.slice(idx + 1);
      if (line.trim() === "") continue;
      out.push(processLine(line));
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    const line = leftover.replace(/\r$/, "");
    if (line.trim() !== "") out.push(processLine(line));
  }

  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + (out.length ? "\n" : "")));
}

await main();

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

// Days since 0001-01-01 (proleptic Gregorian). 0001-01-01 -> 0.
function toDays(y: number, m: number, d: number): number {
  // Count days from year 1 to y-1
  let days = 0;
  const yp = y - 1;
  days += yp * 365;
  days += Math.floor(yp / 4) - Math.floor(yp / 100) + Math.floor(yp / 400);
  for (let i = 1; i < m; i++) days += daysInMonth(y, i);
  days += d - 1;
  return days;
}

function fromDays(total: number): [number, number, number] | null {
  if (total < 0) return null;
  // Max days for 9999-12-31
  const maxDays = toDays(9999, 12, 31);
  if (total > maxDays) return null;

  // Find year: approximate then correct
  let y = Math.floor(total / 365.2425) + 1;
  if (y < 1) y = 1;
  if (y > 9999) y = 9999;
  // Adjust
  while (y > 1 && toDays(y, 1, 1) > total) y--;
  while (y < 9999 && toDays(y + 1, 1, 1) <= total) y++;

  let rem = total - toDays(y, 1, 1);
  let m = 1;
  while (m < 12) {
    const dim = daysInMonth(y, m);
    if (rem < dim) break;
    rem -= dim;
    m++;
  }
  const d = rem + 1;
  return [y, m, d];
}

function pad(n: number, w: number): string {
  return n.toString().padStart(w, "0");
}

function formatDate(y: number, m: number, d: number): string {
  return `${pad(y, 4)}-${pad(m, 2)}-${pad(d, 2)}`;
}

const DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;

function parseDate(s: string): [number, number, number] | null {
  const m = DATE_RE.exec(s);
  if (!m) return null;
  const y = parseInt(m[1], 10);
  const mo = parseInt(m[2], 10);
  const d = parseInt(m[3], 10);
  if (!isValidDate(y, mo, d)) return null;
  return [y, mo, d];
}

const INT_RE = /^-?\d+$/;

function parseDateOrNull(s: string): [number, number, number] | null {
  return parseDate(s);
}

function weekdayName(days: number): string {
  // 0001-01-01 is a Monday in proleptic Gregorian.
  // days = 0 -> Monday
  const names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  const idx = ((days % 7) + 7) % 7;
  return names[idx];
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length < 2 || tokens.length > 3) return "ERR";
  if (tokens.some((t) => t === "")) return "ERR";

  // weekday D
  if (tokens[0] === "weekday") {
    if (tokens.length !== 2) return "ERR";
    const pd = parseDate(tokens[1]);
    if (!pd) return "ERR";
    const days = toDays(pd[0], pd[1], pd[2]);
    return weekdayName(days);
  }

  // D + N or D - D2
  if (tokens.length !== 3) return "ERR";
  const left = parseDateOrNull(tokens[0]);
  if (!left) return "ERR";
  const op = tokens[1];

  if (op === "+") {
    if (!INT_RE.test(tokens[2])) return "ERR";
    const n = parseInt(tokens[2], 10);
    if (!Number.isSafeInteger(n)) return "ERR";
    const base = toDays(left[0], left[1], left[2]);
    const target = base + n;
    const res = fromDays(target);
    if (!res) return "ERR";
    return formatDate(res[0], res[1], res[2]);
  }

  if (op === "-") {
    const right = parseDateOrNull(tokens[2]);
    if (!right) return "ERR";
    const a = toDays(left[0], left[1], left[2]);
    const b = toDays(right[0], right[1], right[2]);
    return (a - b).toString();
  }

  return "ERR";
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buffer = new Uint8Array(1 << 16);

  let pending = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) break;
    pending += decoder.decode(buffer.subarray(0, n), { stream: true });

    let idx: number;
    while ((idx = pending.indexOf("\n")) !== -1) {
      let line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      if (line.endsWith("\r")) line = line.slice(0, -1);
      if (line.trim() === "") continue;
      out.push(processLine(line));
    }
  }
  // Handle trailing content without newline
  if (pending.length > 0) {
    let line = pending;
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.trim() !== "") out.push(processLine(line));
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

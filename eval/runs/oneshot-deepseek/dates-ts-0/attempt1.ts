const isLeap = (y: number): boolean =>
  (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;

const daysInMonth = (y: number, m: number): number => {
  const d = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (m === 2 && isLeap(y)) return 29;
  return d[m - 1];
};

const isValidDate = (y: number, m: number, d: number): boolean => {
  if (y < 1 || y > 9999) return false;
  if (m < 1 || m > 12) return false;
  if (d < 1 || d > daysInMonth(y, m)) return false;
  return true;
};

// Days since 0001-01-01 (proleptic Gregorian)
const toDays = (y: number, m: number, d: number): number => {
  let days = 0;
  // count full years before y
  const y1 = y - 1;
  days += y1 * 365 + Math.floor(y1 / 4) - Math.floor(y1 / 100) + Math.floor(y1 / 400);
  // count full months before m in year y
  for (let i = 1; i < m; i++) days += daysInMonth(y, i);
  days += d - 1;
  return days;
};

const fromDays = (days: number): { y: number; m: number; d: number } | null => {
  if (days < 0) return null;
  // find year
  // approximate
  let y = Math.floor(days / 365.2425) + 1;
  if (y < 1) y = 1;
  // adjust
  while (toDays(y, 1, 1) > days) y--;
  while (y < 9999 && toDays(y + 1, 1, 1) <= days) y++;
  if (y > 9999) return null;
  let rem = days - toDays(y, 1, 1);
  let m = 1;
  while (rem >= daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  return { y, m, d: rem + 1 };
};

const parseDate = (s: string): { y: number; m: number; d: number } | null => {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
  const y = parseInt(s.slice(0, 4), 10);
  const m = parseInt(s.slice(5, 7), 10);
  const d = parseInt(s.slice(8, 10), 10);
  if (!isValidDate(y, m, d)) return null;
  return { y, m, d };
};

const fmt = (y: number, m: number, d: number): string =>
  `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;

const weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

// 0001-01-01 is a Monday in proleptic Gregorian
const weekdayOf = (y: number, m: number, d: number): string => {
  const days = toDays(y, m, d);
  return weekdays[days % 7];
};

const parseIntStrict = (s: string): number | null => {
  if (!/^-?\d+$/.test(s)) return null;
  const n = parseInt(s, 10);
  if (!Number.isSafeInteger(n)) return null;
  return n;
};

const processLine = (line: string): string => {
  const parts = line.split(" ");
  // Token count and structure
  if (parts.length === 3) {
    const [a, op, b] = parts;
    if (op === "+") {
      const dt = parseDate(a);
      const n = parseIntStrict(b);
      if (!dt || n === null) return "ERR";
      const total = toDays(dt.y, dt.m, dt.d) + n;
      if (total < 0) return "ERR";
      const res = fromDays(total);
      if (!res) return "ERR";
      return fmt(res.y, res.m, res.d);
    }
    if (op === "-") {
      const d1 = parseDate(a);
      const d2 = parseDate(b);
      if (!d1 || !d2) return "ERR";
      const diff = toDays(d1.y, d1.m, d1.d) - toDays(d2.y, d2.m, d2.d);
      return String(diff);
    }
    return "ERR";
  }
  if (parts.length === 2) {
    const [cmd, a] = parts;
    if (cmd === "weekday") {
      const dt = parseDate(a);
      if (!dt) return "ERR";
      return weekdayOf(dt.y, dt.m, dt.d);
    }
    return "ERR";
  }
  return "ERR";
};

const main = async (): Promise<void> => {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let leftover = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    const lines = leftover.split("\n");
    leftover = lines.pop() ?? "";
    for (const line of lines) {
      const trimmed = line.replace(/\r$/, "");
      if (trimmed.trim() === "") continue;
      out.push(processLine(trimmed));
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    const trimmed = leftover.replace(/\r$/, "");
    if (trimmed.trim() !== "") out.push(processLine(trimmed));
  }

  const enc = new TextEncoder();
  if (out.length > 0) {
    await Deno.stdout.write(enc.encode(out.join("\n") + "\n"));
  }
};

await main();

const isLeap = (y: number): boolean =>
  (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;

const daysInMonth = (y: number, m: number): number => {
  const d = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (m === 2 && isLeap(y)) return 29;
  return d[m - 1]!;
};

// Days since 0001-01-01 (day 0 = 0001-01-01)
const toOrdinal = (y: number, m: number, d: number): number => {
  // days before year y
  let days = 0;
  // count leap years from 1 to y-1
  const yy = y - 1;
  days += yy * 365 + Math.floor(yy / 4) - Math.floor(yy / 100) + Math.floor(yy / 400);
  for (let i = 1; i < m; i++) days += daysInMonth(y, i);
  days += d - 1;
  return days;
};

const fromOrdinal = (ord: number): [number, number, number] => {
  // find year
  let y = 1;
  // binary-ish: estimate
  let lo = 1, hi = 10000;
  while (lo < hi) {
    const mid = Math.floor((lo + hi) / 2);
    if (toOrdinal(mid, 1, 1) <= ord) lo = mid + 1;
    else hi = mid;
  }
  y = lo - 1;
  let rem = ord - toOrdinal(y, 1, 1);
  let m = 1;
  while (rem >= daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  return [y, m, rem + 1];
};

const MAX_ORD = toOrdinal(9999, 12, 31);

const parseDate = (s: string): [number, number, number] | null => {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!m) return null;
  const y = parseInt(m[1]!, 10);
  const mo = parseInt(m[2]!, 10);
  const d = parseInt(m[3]!, 10);
  if (y < 1 || y > 9999) return null;
  if (mo < 1 || mo > 12) return null;
  if (d < 1 || d > daysInMonth(y, mo)) return null;
  return [y, mo, d];
};

const fmt = (y: number, m: number, d: number): string =>
  `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

const processLine = (line: string): string => {
  const tokens = line.split(" ");
  if (tokens.length === 3 && tokens[1] === "+") {
    const d = parseDate(tokens[0]!);
    if (!d) return "ERR";
    if (!/^-?\d+$/.test(tokens[2]!)) return "ERR";
    const n = parseInt(tokens[2]!, 10);
    const ord = toOrdinal(...d) + n;
    if (ord < 0 || ord > MAX_ORD) return "ERR";
    const [y, m, dd] = fromOrdinal(ord);
    return fmt(y, m, dd);
  }
  if (tokens.length === 3 && tokens[1] === "-") {
    const d1 = parseDate(tokens[0]!);
    const d2 = parseDate(tokens[2]!);
    if (!d1 || !d2) return "ERR";
    const diff = toOrdinal(...d1) - toOrdinal(...d2);
    return String(diff);
  }
  if (tokens.length === 2 && tokens[0] === "weekday") {
    const d = parseDate(tokens[1]!);
    if (!d) return "ERR";
    const ord = toOrdinal(...d);
    // 0001-01-01 is Monday
    return WEEKDAYS[ord % 7]!;
  }
  return "ERR";
};

const input = await new Response(Deno.stdin.readable).text();
const lines = input.split("\n");
const out: string[] = [];
for (const line of lines) {
  if (line.trim() === "") continue;
  out.push(processLine(line));
}
console.log(out.join("\n"));

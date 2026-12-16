const MIN_DAY = daysFromCivil(1, 1, 1);
const MAX_DAY = daysFromCivil(9999, 12, 31);

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  const d = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (m === 2 && isLeap(y)) return 29;
  return d[m - 1];
}

function daysFromCivil(y: number, m: number, d: number): number {
  y -= m <= 2 ? 1 : 0;
  const era = Math.floor(y / 400);
  const yoe = y - era * 400;
  const doy = Math.floor((153 * (m + (m > 2 ? -3 : 9)) + 2) / 5) + d - 1;
  const doe = yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy;
  return era * 146097 + doe - 719468;
}

function civilFromDays(z: number): [number, number, number] {
  z += 719468;
  const era = Math.floor(z / 146097);
  const doe = z - era * 146097;
  const yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
  const y = yoe + era * 400;
  const doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
  const mp = Math.floor((5 * doy + 2) / 153);
  const d = doy - Math.floor((153 * mp + 2) / 5) + 1;
  const m = mp + (mp < 10 ? 3 : -9);
  return [y + (m <= 2 ? 1 : 0), m, d];
}

function pad(n: number, w: number): string {
  return n.toString().padStart(w, "0");
}

function formatDate(y: number, m: number, d: number): string {
  return `${pad(y, 4)}-${pad(m, 2)}-${pad(d, 2)}`;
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

const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

function weekdayOf(y: number, m: number, d: number): string {
  const days = daysFromCivil(y, m, d);
  const idx = ((days + 4) % 7 + 7) % 7;
  return WEEKDAYS[idx];
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 3) {
    const [a, op, b] = tokens;
    if (op === "+" || op === "-") {
      const dateA = parseDate(a);
      if (!dateA) return "ERR";
      if (op === "+") {
        if (!/^-?\d+$/.test(b)) return "ERR";
        const n = parseInt(b, 10);
        const base = daysFromCivil(dateA[0], dateA[1], dateA[2]);
        const target = base + n;
        if (target < MIN_DAY || target > MAX_DAY) return "ERR";
        const [y, m, d] = civilFromDays(target);
        return formatDate(y, m, d);
      } else {
        const dateB = parseDate(b);
        if (!dateB) return "ERR";
        const da = daysFromCivil(dateA[0], dateA[1], dateA[2]);
        const db = daysFromCivil(dateB[0], dateB[1], dateB[2]);
        return (da - db).toString();
      }
    }
    return "ERR";
  } else if (tokens.length === 2) {
    const [kw, a] = tokens;
    if (kw === "weekday") {
      const date = parseDate(a);
      if (!date) return "ERR";
      return weekdayOf(date[0], date[1], date[2]);
    }
    return "ERR";
  }
  return "ERR";
}

const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
for await (const chunk of Deno.stdin.readable) {
  chunks.push(chunk);
}
let total = 0;
for (const c of chunks) total += c.length;
const buf = new Uint8Array(total);
let off = 0;
for (const c of chunks) { buf.set(c, off); off += c.length; }
const input = decoder.decode(buf);

const lines = input.split("\n");
const out: string[] = [];
for (const line of lines) {
  if (line.trim() === "") continue;
  out.push(processLine(line));
}
console.log(out.join("\n"));

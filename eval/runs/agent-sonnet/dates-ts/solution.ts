const MIN = 0, MAX = 0;
void MIN; void MAX;

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}
function dim(y: number, m: number): number {
  return [31, isLeap(y) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1];
}
function toDays(y: number, m: number, d: number): number {
  const yy = m <= 2 ? y - 1 : y;
  const era = Math.floor(yy / 400);
  const yoe = yy - era * 400;
  const mp = (m + 9) % 12;
  const doy = Math.floor((153 * mp + 2) / 5) + d - 1;
  const doe = yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy;
  return era * 146097 + doe - 719468;
}
function fromDays(z0: number): [number, number, number] {
  const z = z0 + 719468;
  const era = Math.floor(z / 146097);
  const doe = z - era * 146097;
  const yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
  const doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
  const mp = Math.floor((5 * doy + 2) / 153);
  const d = doy - Math.floor((153 * mp + 2) / 5) + 1;
  const m = mp < 10 ? mp + 3 : mp - 9;
  const y = yoe + era * 400 + (m <= 2 ? 1 : 0);
  return [y, m, d];
}
function parseDate(s: string): number | null {
  const r = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!r) return null;
  const y = Number(r[1]), m = Number(r[2]), d = Number(r[3]);
  if (y < 1 || m < 1 || m > 12 || d < 1 || d > dim(y, m)) return null;
  return toDays(y, m, d);
}
const LO = toDays(1, 1, 1), HI = toDays(9999, 12, 31);
const pad = (n: number, w: number) => String(n).padStart(w, "0");
const NAMES = ["Thursday", "Friday", "Saturday", "Sunday", "Monday", "Tuesday", "Wednesday"];

function solve(line: string): string {
  const t = line.split(" ");
  if (t.length === 2 && t[0] === "weekday") {
    const d = parseDate(t[1]);
    if (d === null) return "ERR";
    return NAMES[((d % 7) + 7) % 7];
  }
  if (t.length === 3 && t[1] === "+") {
    const d = parseDate(t[0]);
    if (d === null || !/^-?\d+$/.test(t[2])) return "ERR";
    const r = d + Number(t[2]);
    if (!(r >= LO && r <= HI)) return "ERR";
    const [y, m, dd] = fromDays(r);
    return `${pad(y, 4)}-${pad(m, 2)}-${pad(dd, 2)}`;
  }
  if (t.length === 3 && t[1] === "-") {
    const a = parseDate(t[0]), b = parseDate(t[2]);
    if (a === null || b === null) return "ERR";
    return String(a - b);
  }
  return "ERR";
}

const text = new TextDecoder().decode(await new Response(Deno.stdin.readable).arrayBuffer());
const out: string[] = [];
for (const raw of text.split("\n")) {
  const line = raw.endsWith("\r") ? raw.slice(0, -1) : raw;
  if (line.trim() === "") continue;
  out.push(solve(line));
}
if (out.length) console.log(out.join("\n"));

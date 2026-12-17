// Calendar arithmetic on the proleptic Gregorian calendar, 0001-01-01 .. 9999-12-31.
// Dates are represented as a day number: 0 = 0001-01-01, MAX_DN = 9999-12-31.

const MAX_DN = 3652058;
const MAX_ABS_N = 10_000_000n;

const WEEKDAYS: readonly string[] = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];

function floorDiv(a: number, b: number): number {
  return Math.floor(a / b);
}

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  if (m === 2) {
    return isLeap(y) ? 29 : 28;
  }
  return m === 4 || m === 6 || m === 9 || m === 11 ? 30 : 31;
}

// Day number of a civil date (Howard Hinnant's algorithm, shifted so 0001-01-01 is 0).
function daysFromCivil(y0: number, m: number, d: number): number {
  const y = m <= 2 ? y0 - 1 : y0;
  const era = floorDiv(y, 400);
  const yoe = y - era * 400;
  const mp = m > 2 ? m - 3 : m + 9;
  const doy = floorDiv(153 * mp + 2, 5) + d - 1;
  const doe = yoe * 365 + floorDiv(yoe, 4) - floorDiv(yoe, 100) + doy;
  return era * 146097 + doe - 306;
}

// Civil date (year, month, day) of a day number.
function civilFromDays(dn: number): { y: number; m: number; d: number } {
  // Shift to Hinnant's epoch (0000-03-01); 0001-01-01 is day 306 of that count.
  const z = dn + 306;
  const era = floorDiv(z, 146097);
  const doe = z - era * 146097;
  const yoe = floorDiv(
    doe - floorDiv(doe, 1460) + floorDiv(doe, 36524) - floorDiv(doe, 146096),
    365,
  );
  const doy = doe - (365 * yoe + floorDiv(yoe, 4) - floorDiv(yoe, 100));
  const mp = floorDiv(5 * doy + 2, 153);
  const d = doy - floorDiv(153 * mp + 2, 5) + 1;
  const m = mp < 10 ? mp + 3 : mp - 9;
  const y = yoe + era * 400 + (m <= 2 ? 1 : 0);
  return { y, m, d };
}

function formatDate(dn: number): string {
  const { y, m, d } = civilFromDays(dn);
  const yy = String(y).padStart(4, "0");
  const mm = String(m).padStart(2, "0");
  const dd = String(d).padStart(2, "0");
  return `${yy}-${mm}-${dd}`;
}

// Parses a strict YYYY-MM-DD date that exists and lies in range; null otherwise.
function parseDate(s: string): number | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (match === null) {
    return null;
  }
  const y = Number(match[1]);
  const m = Number(match[2]);
  const d = Number(match[3]);
  if (y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 || d > daysInMonth(y, m)) {
    return null;
  }
  return daysFromCivil(y, m, d);
}

// Parses a (possibly negative) integer; null if malformed or absurdly large.
function parseOffset(s: string): number | null {
  if (!/^-?\d+$/.test(s)) {
    return null;
  }
  const big = BigInt(s);
  const abs = big < 0n ? -big : big;
  if (abs > MAX_ABS_N) {
    return null;
  }
  return Number(big);
}

function processLine(line: string): string {
  const t = line.split(" ");

  if (t.length === 2 && t[0] === "weekday") {
    const dn = parseDate(t[1]);
    if (dn === null) {
      return "ERR";
    }
    const idx = ((dn % 7) + 7) % 7;
    return WEEKDAYS[idx];
  }

  if (t.length === 3 && t[1] === "+") {
    const dn = parseDate(t[0]);
    const n = parseOffset(t[2]);
    if (dn === null || n === null) {
      return "ERR";
    }
    const result = dn + n;
    if (result < 0 || result > MAX_DN) {
      return "ERR";
    }
    return formatDate(result);
  }

  if (t.length === 3 && t[1] === "-") {
    const a = parseDate(t[0]);
    const b = parseDate(t[2]);
    if (a === null || b === null) {
      return "ERR";
    }
    return String(a - b);
  }

  return "ERR";
}

async function main(): Promise<void> {
  const data = await new Response(Deno.stdin.readable).text();
  const out: string[] = [];
  for (const raw of data.split("\n")) {
    const line = raw.endsWith("\r") ? raw.slice(0, -1) : raw;
    if (line.trim() === "") {
      continue;
    }
    out.push(processLine(line));
  }
  if (out.length > 0) {
    console.log(out.join("\n"));
  }
}

await main();

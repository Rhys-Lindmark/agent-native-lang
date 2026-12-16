const DAYS_IN_MONTH = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function isLeap(y: number): boolean {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y: number, m: number): number {
  if (m === 2) return isLeap(y) ? 29 : 28;
  return DAYS_IN_MONTH[m];
}

function parseDate(s: string): { y: number; m: number; d: number } | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!match) return null;
  const y = parseInt(match[1], 10);
  const m = parseInt(match[2], 10);
  const d = parseInt(match[3], 10);
  if (y < 1 || y > 9999) return null;
  if (m < 1 || m > 12) return null;
  if (d < 1 || d > daysInMonth(y, m)) return null;
  return { y, m, d };
}

function daysFromEpoch(y: number, m: number, d: number): number {
  // Days since 0001-01-01 (which is day 0). Use a civil-based formula.
  let yy = y;
  if (m <= 2) yy -= 1;
  const era = Math.floor(yy / 400);
  const yoe = yy - era * 400;
  const mp = (m + 9) % 12;
  const doy = Math.floor((153 * mp + 2) / 5) + d - 1;
  const doe = yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy;
  return era * 146097 + doe;
}

function fromEpoch(days: number): { y: number; m: number; d: number } | null {
  if (days < 0 || days > daysFromEpoch(9999, 12, 31)) return null;
  const era = Math.floor(days / 146097);
  const doe = days - era * 146097;
  const yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
  const y = yoe + era * 400;
  const doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
  const mp = Math.floor((5 * doy + 2) / 153);
  const d = doy - Math.floor((153 * mp + 2) / 5) + 1;
  const m = (mp + 2) % 12 + 1;
  const year = m <= 2 ? y + 1 : y;
  return { y: year, m, d };
}

function formatDate(y: number, m: number, d: number): string {
  return `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
}

const WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

function weekdayName(y: number, m: number, d: number): string {
  // 0001-01-01 is a Monday. daysFromEpoch gives 0 for that date.
  const days = daysFromEpoch(y, m, d);
  return WEEKDAYS[((days % 7) + 7) % 7];
}

function processLine(line: string): string {
  const tokens = line.split(" ");
  if (tokens.length === 3) {
    const [a, op, b] = tokens;
    if (op === "+") {
      const date = parseDate(a);
      if (!date) return "ERR";
      if (!/^-?\d+$/.test(b)) return "ERR";
      const n = parseInt(b, 10);
      if (!Number.isSafeInteger(n)) return "ERR";
      const base = daysFromEpoch(date.y, date.m, date.d);
      const target = base + n;
      const res = fromEpoch(target);
      if (!res) return "ERR";
      return formatDate(res.y, res.m, res.d);
    } else if (op === "-") {
      const d1 = parseDate(a);
      const d2 = parseDate(b);
      if (!d1 || !d2) return "ERR";
      return String(daysFromEpoch(d1.y, d1.m, d1.d) - daysFromEpoch(d2.y, d2.m, d2.d));
    }
    return "ERR";
  } else if (tokens.length === 2) {
    const [cmd, a] = tokens;
    if (cmd !== "weekday") return "ERR";
    const date = parseDate(a);
    if (!date) return "ERR";
    return weekdayName(date.y, date.m, date.d);
  }
  return "ERR";
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let leftover = "";
  const outParts: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      const rawLine = leftover.slice(0, idx);
      leftover = leftover.slice(idx + 1);
      const line = rawLine.endsWith("\r") ? rawLine.slice(0, -1) : rawLine;
      if (line.trim() === "") continue;
      outParts.push(processLine(line));
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    const line = leftover.endsWith("\r") ? leftover.slice(0, -1) : leftover;
    if (line.trim() !== "") outParts.push(processLine(line));
  }

  if (outParts.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(outParts.join("\n") + "\n"));
  }
}

await main();

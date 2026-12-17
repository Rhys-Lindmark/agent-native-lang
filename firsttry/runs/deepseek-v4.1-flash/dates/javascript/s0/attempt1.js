'use strict';

const fs = require('fs');

// ---------- Calendar helpers ----------

function isLeap(y) {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

function daysInMonth(y, m) {
  switch (m) {
    case 1: case 3: case 5: case 7: case 8: case 10: case 12: return 31;
    case 4: case 6: case 9: case 11: return 30;
    case 2: return isLeap(y) ? 29 : 28;
    default: return 0;
  }
}

function validDate(y, m, d) {
  if (y < 1 || y > 9999) return false;
  if (m < 1 || m > 12) return false;
  if (d < 1 || d > daysInMonth(y, m)) return false;
  return true;
}

// Days since 0001-01-01 (which we call day 0). 0001-01-01 is Monday.
function daysFromEpoch(y, m, d) {
  // Count days in years before y
  let yy = y - 1;
  let days = yy * 365 + Math.floor(yy / 4) - Math.floor(yy / 100) + Math.floor(yy / 400);
  for (let mm = 1; mm < m; mm++) days += daysInMonth(y, mm);
  days += d - 1;
  return days;
}

function fromEpochDays(n) {
  // Find year
  // 400-year cycle = 146097 days
  let cycles = Math.floor(n / 146097);
  let rem = n - cycles * 146097;
  let y = cycles * 400 + 1;
  // Advance by years within cycle
  while (true) {
    let yd = isLeap(y) ? 366 : 365;
    if (rem >= yd) { rem -= yd; y++; }
    else break;
  }
  // Find month
  let m = 1;
  while (true) {
    let md = daysInMonth(y, m);
    if (rem >= md) { rem -= md; m++; }
    else break;
  }
  let d = rem + 1;
  return [y, m, d];
}

function pad4(n) { return String(n).padStart(4, '0'); }
function pad2(n) { return String(n).padStart(2, '0'); }

function formatDate(y, m, d) {
  return pad4(y) + '-' + pad2(m) + '-' + pad2(d);
}

// ---------- Parsing ----------

const DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;

function parseDate(tok) {
  const m = DATE_RE.exec(tok);
  if (!m) return null;
  const y = parseInt(m[1], 10), mo = parseInt(m[2], 10), d = parseInt(m[3], 10);
  if (!validDate(y, mo, d)) return null;
  return { y, m: mo, d, days: daysFromEpoch(y, mo, d) };
}

// Integer with optional sign, no leading zeros requirement but must be valid
const INT_RE = /^[+-]?\d+$/;

function parseIntStrict(tok) {
  if (!INT_RE.test(tok)) return null;
  // Avoid huge numbers causing overflow issues; we handle range via result check
  const v = Number(tok);
  if (!Number.isFinite(v)) return null;
  return v;
}

// ---------- Weekday ----------
const WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

function weekdayName(days) {
  // day 0 = 0001-01-01 = Monday
  const idx = ((days % 7) + 7) % 7;
  return WEEKDAYS[idx];
}

// ---------- Range check ----------
const MIN_DAYS = daysFromEpoch(1, 1, 1);       // 0
const MAX_DAYS = daysFromEpoch(9999, 12, 31);

// ---------- Main ----------

function processLine(line) {
  const tokens = line.split(' ');
  // Must be separated by single spaces => no empty tokens
  for (const t of tokens) if (t === '') return 'ERR';

  if (tokens.length === 3 && tokens[1] === '+') {
    const date = parseDate(tokens[0]);
    const n = parseIntStrict(tokens[2]);
    if (!date || n === null) return 'ERR';
    const result = date.days + n;
    if (result < MIN_DAYS || result > MAX_DAYS) return 'ERR';
    const [y, m, d] = fromEpochDays(result);
    return formatDate(y, m, d);
  }

  if (tokens.length === 3 && tokens[1] === '-') {
    const d1 = parseDate(tokens[0]);
    const d2 = parseDate(tokens[2]);
    if (!d1 || !d2) return 'ERR';
    return String(d1.days - d2.days);
  }

  if (tokens.length === 2 && tokens[0] === 'weekday') {
    const date = parseDate(tokens[1]);
    if (!date) return 'ERR';
    return weekdayName(date.days);
  }

  return 'ERR';
}

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    input = '';
  }
  const lines = input.split('\n');
  const out = [];
  for (const raw of lines) {
    const line = raw.replace(/\r$/, '');
    if (line.trim() === '') continue;
    out.push(processLine(line));
  }
  if (out.length) process.stdout.write(out.join('\n') + '\n');
}

main();
process.exit(0);

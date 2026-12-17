'use strict';

const fs = require('fs');

function isLeap(y) {
  return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
}

const mdays = [31,28,31,30,31,30,31,31,30,31,30,31];

function daysInMonth(y, m) {
  if (m === 2) return isLeap(y) ? 29 : 28;
  return mdays[m-1];
}

function validDate(y, m, d) {
  if (y < 1 || y > 9999) return false;
  if (m < 1 || m > 12) return false;
  if (d < 1 || d > daysInMonth(y, m)) return false;
  return true;
}

function toDays(y, m, d) {
  let yy = y - 1;
  let days = yy * 365 + Math.floor(yy / 4) - Math.floor(yy / 100) + Math.floor(yy / 400);
  for (let i = 1; i < m; i++) days += daysInMonth(y, i);
  days += d - 1;
  return days;
}

function fromDays(n) {
  let est = Math.floor(n / 365.2425) + 1;
  if (est < 1) est = 1;
  if (est > 9999) est = 9999;
  while (est > 1 && toDays(est, 1, 1) > n) est--;
  while (est < 9999 && toDays(est + 1, 1, 1) <= n) est++;
  const y = est;
  let rem = n - toDays(y, 1, 1);
  let m = 1;
  while (rem >= daysInMonth(y, m)) {
    rem -= daysInMonth(y, m);
    m++;
  }
  const d = rem + 1;
  return [y, m, d];
}

function pad(n, w) {
  let s = String(n);
  while (s.length < w) s = '0' + s;
  return s;
}

function fmt(y, m, d) {
  return pad(y, 4) + '-' + pad(m, 2) + '-' + pad(d, 2);
}

function parseDate(s) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
  const y = parseInt(s.slice(0,4), 10);
  const m = parseInt(s.slice(5,7), 10);
  const d = parseInt(s.slice(8,10), 10);
  if (!validDate(y, m, d)) return null;
  return [y, m, d];
}

const WEEKDAYS = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];

function weekdayIndex(y, m, d) {
  return toDays(y, m, d) % 7;
}

function processLine(line) {
  const tokens = line.split(' ');
  for (const t of tokens) if (t === '') return 'ERR';

  // D + N  → 3 tokens
  if (tokens.length === 3 && tokens[1] === '+') {
    const d = parseDate(tokens[0]);
    if (!d) return 'ERR';
    if (!/^-?\d+$/.test(tokens[2])) return 'ERR';
    const n = parseInt(tokens[2], 10);
    const base = toDays(d[0], d[1], d[2]);
    const target = base + n;
    if (target < 0 || target > toDays(9999, 12, 31)) return 'ERR';
    const [y, m, dd] = fromDays(target);
    return fmt(y, m, dd);
  }

  // D1 - D2  → 3 tokens
  if (tokens.length === 3 && tokens[1] === '-') {
    const d1 = parseDate(tokens[0]);
    const d2 = parseDate(tokens[2]);
    if (!d1 || !d2) return 'ERR';
    return String(toDays(d1[0], d1[1], d1[2]) - toDays(d2[0], d2[1], d2[2]));
  }

  // weekday D  → 2 tokens
  if (tokens.length === 2 && tokens[0] === 'weekday') {
    const d = parseDate(tokens[1]);
    if (!d) return 'ERR';
    return WEEKDAYS[weekdayIndex(d[0], d[1], d[2])];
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
  for (let line of lines) {
    if (line.endsWith('\r')) line = line.slice(0, -1);
    if (line.trim() === '') continue;
    out.push(processLine(line));
  }
  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

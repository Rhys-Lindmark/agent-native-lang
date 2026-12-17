// TypeScript 5.9 program compiled with:
// tsc --strict --target es2022 --module nodenext
// Run with Node 22 using CommonJS module system.

import { createInterface } from 'node:readline';

type DateStr = `${number}-${number}-${number}`;
type ParsedDate = { year: number; month: number; day: number };

const rl = createInterface({
  input: process.stdin,
  output: process.stdout,
});

function isLeapYear(year: number): boolean {
  if (year % 4 !== 0) return false;
  if (year % 100 !== 0) return true;
  return year % 400 === 0;
}

function validateDate({ year, month, day }: ParsedDate): boolean {
  if (year < 1 || year > 9999) return false;
  if (month < 1 || month > 12) return false;
  const monthDays = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (isLeapYear(year)) monthDays[2] = 29;
  const maxDays = monthDays[month];
  if (day < 1 || day > maxDays) return false;
  return true;
}

function parseDate(dateStr: string): ParsedDate | null {
  const parts = dateStr.split('-');
  if (parts.length !== 3) return null;
  const year = parseInt(parts[0], 10);
  const month = parseInt(parts[1], 10);
  const day = parseInt(parts[2], 10);
  if (isNaN(year) || isNaN(month) || isNaN(day)) return null;
  if (!validateDate({ year, month, day })) return null;
  return { year, month, day };
}

function dateToDays({ year, month, day }: ParsedDate): number {
  let days = 0;
  for (let y = 1; y < year; y++) {
    days += isLeapYear(y) ? 366 : 365;
  }
  const monthDays = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (isLeapYear(year)) monthDays[2] = 29;
  for (let m = 1; m < month; m++) {
    days += monthDays[m];
  }
  days += day - 1;
  return days;
}

function daysToDate(days: number): ParsedDate | null {
  if (days < 0) return null;
  let year = 1;
  while (true) {
    const daysInYear = isLeapYear(year) ? 366 : 365;
    if (days < daysInYear) break;
    days -= daysInYear;
    year++;
    if (year > 9999) return null;
  }
  const monthDays = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (isLeapYear(year)) monthDays[2] = 29;
  let month = 1;
  while (true) {
    const daysInMonth = monthDays[month];
    if (days < daysInMonth) break;
    days -= daysInMonth;
    month++;
  }
  const day = days + 1;
  return { year, month, day };
}

function formatDate({ year, month, day }: ParsedDate): DateStr {
  const y = year.toString().padStart(4, '0');
  const m = month.toString().padStart(2, '0');
  const d = day.toString().padStart(2, '0');
  return `${y}-${m}-${d}` as DateStr;
}

function weekdayName(days: number): string {
  const names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  return names[days % 7];
}

function processLine(line: string): string {
  const tokens = line.trim().split(/\s+/);
  if (tokens.length === 0) return 'ERR';

  if (tokens[0] === 'weekday' && tokens.length === 2) {
    const date = parseDate(tokens[1]);
    if (!date) return 'ERR';
    const days = dateToDays(date);
    return weekdayName(days);
  }

  if (tokens.length === 3) {
    if (tokens[1] === '+' && tokens[2].startsWith('+')) {
      const date = parseDate(tokens[0]);
      const nStr = tokens[2].slice(1);
      const n = parseInt(nStr, 10);
      if (isNaN(n)) return 'ERR';
      const dateObj = date;
      if (!dateObj) return 'ERR';
      const startDays = dateToDays(dateObj);
      const resultDays = startDays + n;
      const resultDate = daysToDate(resultDays);
      if (!resultDate) return 'ERR';
      return formatDate(resultDate);
    }
  }

  if (tokens.length === 3 && tokens[1] === '-') {
    const d1 = parseDate(tokens[0]);
    const d2 = parseDate(tokens[2]);
    if (!d1 || !d2) return 'ERR';
    const days1 = dateToDays(d1);
    const days2 = dateToDays(d2);
    if (days1 === null || days2 === null) return 'ERR';
    const diff = days1 - days2;
    return diff.toString();
  }

  return 'ERR';
}

rl.on('line', (line) => {
  const result = processLine(line);
  console.log(result);
});

rl.on('close', () => {
  process.exit(0);
});

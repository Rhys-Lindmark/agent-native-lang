'use strict';

const readline = require('readline');

function isLeapYear(year) {
  return (year % 4 === 0 && year % 100 !== 0) || (year % 400 === 0);
}

function daysInMonth(year, month) {
  const mdays = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (month === 2 && isLeapYear(year)) {
    return 29;
  }
  return mdays[month - 1];
}

// Convert a valid date to a day number (days since 0001-01-01, which is day 0)
function dateToDays(year, month, day) {
  // Days in complete years before this year
  let y = year - 1;
  let days = y * 365 + Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400);
  
  // Add days for complete months in current year
  for (let m = 1; m < month; m++) {
    days += daysInMonth(year, m);
  }
  
  // Add remaining days (day - 1 because day 1 of Jan is offset 0 from start of year)
  days += (day - 1);
  
  return days;
}

// Convert a day number back to a date string YYYY-MM-DD
function daysToDate(days) {
  // Binary search or iterative approach. Since range is small enough, we can do it efficiently.
  // We need to find year such that dateToDays(year, 1, 1) <= days < dateToDays(year+1, 1, 1)
  
  // Estimate year: average 365.2425 days per year
  let year = Math.floor(days / 365.2425) + 1;
  if (year < 1) year = 1;
  if (year > 9999) year = 9999;
  
  // Adjust year
  while (true) {
    let startOfYear = dateToDays(year, 1, 1);
    let endOfYear = dateToDays(year + 1, 1, 1);
    if (startOfYear <= days && days < endOfYear) {
      break;
    } else if (days < startOfYear) {
      year--;
    } else {
      year++;
    }
  }
  
  let remaining = days - dateToDays(year, 1, 1);
  let month = 1;
  while (month <= 12) {
    let dim = daysInMonth(year, month);
    if (remaining < dim) {
      break;
    }
    remaining -= dim;
    month++;
  }
  
  let day = remaining + 1;
  
  return `${String(year).padStart(4, '0')}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
}

function isValidDate(year, month, day) {
  if (year < 1 || year > 9999) return false;
  if (month < 1 || month > 12) return false;
  if (day < 1 || day > daysInMonth(year, month)) return false;
  return true;
}

function parseDate(str) {
  // Expected format: YYYY-MM-DD
  if (!/^\d{4}-\d{2}-\d{2}$/.test(str)) {
    return null;
  }
  const parts = str.split('-');
  const year = parseInt(parts[0], 10);
  const month = parseInt(parts[1], 10);
  const day = parseInt(parts[2], 10);
  
  if (!isValidDate(year, month, day)) {
    return null;
  }
  
  return { year, month, day };
}

function processLine(line) {
  // Trim trailing newline but keep internal spaces as-is? The problem says tokens separated by single spaces.
  // Let's split by space and filter empty strings? No, "Tokens are separated by single spaces" implies no extra spaces.
  // But leading/trailing whitespace on the line might exist. Let's trim the whole line first.
  const trimmed = line.trim();
  if (trimmed === '') {
    return null; // skip blank lines
  }
  
  const tokens = trimmed.split(' ');
  
  if (tokens.length === 3) {
    // Could be "D + N", "D1 - D2", or "weekday D"
    if (tokens[0] === 'weekday') {
      // weekday D
      const d = parseDate(tokens[1]);
      if (!d) return 'ERR';
      const days = dateToDays(d.year, d.month, d.day);
      // Check result within range
      if (days < 0 || days > dateToDays(9999, 12, 31)) return 'ERR';
      
      // Compute weekday. 
      // We need a reference. 0001-01-01 is a Monday in proleptic Gregorian? 
      // Actually, let's verify with known date: 2024-01-01 is Monday.
      // Let's compute days since epoch and mod 7.
      // If 0001-01-01 is day 0, what weekday is it?
      // Known: 2024-01-01 is Monday.
      // Let's just use Zeller's congruence or similar, or compute relative to a known anchor.
      
      // Alternative: Use JavaScript Date object? No, it uses local timezone and has issues with proleptic Gregorian before 1970 sometimes, and also JS Date uses UTC internally but getDay() depends on timezone if not careful. Better to avoid native Date for correctness across environments.
      
      // Let's determine the weekday of 0001-01-01.
      // According to historical/proleptic Gregorian calendar calculations:
      // 0001-01-01 was a Monday.
      // Let's double check with 2024-01-01.
      // Days between 0001-01-01 and 2024-01-01:
      // Years 1..2023 = 2023 years.
      // Leap years: floor(2023/4)-floor(2023/100)+floor(2023/400) = 505 - 20 + 5 = 490 leap years.
      // Total days = 2023*365 + 490 = 738395 + 490 = 738885.
      // 738885 % 7 = ?
      // 738885 / 7 = 105555 exactly? 7*105555 = 738885. Yes.
      // So 738885 is divisible by 7. That means 2024-01-01 is same weekday as 0001-01-01.
      // Since 2024-01-01 is Monday, 0001-01-01 is Monday.
      
      const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
      const wdIndex = ((days % 7) + 7) % 7;
      return weekdays[wdIndex];
      
    } else {
      // D + N or D1 - D2
      const op = tokens[1];
      const left = parseDate(tokens[0]);
      if (!left) return 'ERR';
      
      if (op === '+') {
        // D + N
        const nStr = tokens[2];
        // Must be integer, possibly negative
        if (!/^[+-]?\d+$/.test(nStr)) return 'ERR';
        const n = parseInt(nStr, 10);
        
        const baseDays = dateToDays(left.year, left.month, left.day);
        const resultDays = baseDays + n;
        
        // Check bounds
        const minDays = 0; // 0001-01-01
        const maxDays = dateToDays(9999, 12, 31);
        
        if (resultDays < minDays || resultDays > maxDays) return 'ERR';
        
        return daysToDate(resultDays);
        
      } else if (op === '-') {
        // D1 - D2
        const right = parseDate(tokens[2]);
        if (!right) return 'ERR';
        
        const d1 = dateToDays(left.year, left.month, left.day);
        const d2 = dateToDays(right.year, right.month, right.day);
        
        const diff = d1 - d2;
        return String(diff);
        
      } else {
        return 'ERR';
      }
    }
  } else {
    return 'ERR';
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line) => {
  const result = processLine(line);
  if (result !== null) {
    console.log(result);
  }
});

rl.on('close', () => {
  process.exit(0);
});

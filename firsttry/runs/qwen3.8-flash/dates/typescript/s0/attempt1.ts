import * as readline from 'readline';

// Proleptic Gregorian calendar utilities for dates 0001-01-01 to 9999-12-31

function isLeapYear(year: number): boolean {
    return (year % 4 === 0 && year % 100 !== 0) || (year % 400 === 0);
}

const daysInMonthCommon = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const daysInMonthLeap = [0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function daysInMonth(year: number, month: number): number {
    if (month < 1 || month > 12) return -1;
    return isLeapYear(year) ? daysInMonthLeap[month] : daysInMonthCommon[month];
}

function isValidDate(year: number, month: number, day: number): boolean {
    if (year < 1 || year > 9999) return false;
    if (month < 1 || month > 12) return false;
    const dim = daysInMonth(year, month);
    if (day < 1 || day > dim) return false;
    return true;
}

// Convert date to a serial day number (days since 0001-01-01, which is day 0)
function dateToSerial(year: number, month: number, day: number): number {
    // Count days in full years before this year
    let totalDays = 0;
    for (let y = 1; y < year; y++) {
        totalDays += isLeapYear(y) ? 366 : 365;
    }
    // Count days in months before this month in the current year
    const dim = isLeapYear(year) ? daysInMonthLeap : daysInMonthCommon;
    for (let m = 1; m < month; m++) {
        totalDays += dim[m];
    }
    // Add remaining days (day - 1 because day 1 contributes 0 extra after full months)
    totalDays += (day - 1);
    return totalDays;
}

// Convert serial day number back to date. Assumes serial is within valid range.
function serialToDate(serial: number): { year: number; month: number; day: number } | null {
    if (serial < 0) return null;
    
    // Binary search or linear scan for year
    // Max days from 0001-01-01 to 9999-12-31
    const maxSerial = dateToSerial(9999, 12, 31);
    if (serial > maxSerial) return null;
    
    let year = 1;
    let remaining = serial;
    
    while (year <= 9999) {
        const daysInYear = isLeapYear(year) ? 366 : 365;
        if (remaining < daysInYear) {
            break;
        }
        remaining -= daysInYear;
        year++;
    }
    
    if (year > 9999) return null;
    
    const dim = isLeapYear(year) ? daysInMonthLeap : daysInMonthCommon;
    let month = 1;
    while (month <= 12) {
        if (remaining < dim[month]) {
            break;
        }
        remaining -= dim[month];
        month++;
    }
    
    if (month > 12) return null;
    
    const day = remaining + 1;
    
    if (!isValidDate(year, month, day)) return null;
    
    return { year, month, day };
}

function formatDate(year: number, month: number, day: number): string {
    const ys = String(year).padStart(4, '0');
    const ms = String(month).padStart(2, '0');
    const ds = String(day).padStart(2, '0');
    return `${ys}-${ms}-${ds}`;
}

function parseDate(s: string): { year: number; month: number; day: number } | null {
    // Expect YYYY-MM-DD exactly
    if (s.length !== 10) return null;
    if (s[4] !== '-' || s[7] !== '-') return null;
    
    const yearStr = s.substring(0, 4);
    const monthStr = s.substring(5, 7);
    const dayStr = s.substring(8, 10);
    
    if (!/^\d{4}$/.test(yearStr)) return null;
    if (!/^\d{2}$/.test(monthStr)) return null;
    if (!/^\d{2}$/.test(dayStr)) return null;
    
    const year = parseInt(yearStr, 10);
    const month = parseInt(monthStr, 10);
    const day = parseInt(dayStr, 10);
    
    if (!isValidDate(year, month, day)) return null;
    
    return { year, month, day };
}

function weekdayName(serial: number): string {
    // 0001-01-01 was a Monday in proleptic Gregorian? Let's verify.
    // Actually, we need to know what day of week 0001-01-01 is.
    // According to standard references, 0001-01-01 in proleptic Gregorian is a Monday.
    // Let me double-check: Many sources say Jan 1, 1 AD (proleptic Gregorian) was a Monday.
    // We'll assume serial 0 = Monday.
    // Days: 0=Mon, 1=Tue, 2=Wed, 3=Thu, 4=Fri, 5=Sat, 6=Sun
    const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const index = ((serial % 7) + 7) % 7;
    return weekdays[index];
}

function processLine(line: string): string {
    const trimmed = line.trim();
    if (trimmed === '') return ''; // Should not happen per spec (non-blank lines), but safe
    
    // Try to match patterns:
    // D + N
    // D1 - D2
    // weekday D
    
    // Check for "weekday" prefix
    if (trimmed.startsWith('weekday ')) {
        const rest = trimmed.substring(8).trim();
        if (rest === '') return 'ERR';
        const d = parseDate(rest);
        if (!d) return 'ERR';
        const serial = dateToSerial(d.year, d.month, d.day);
        return weekdayName(serial);
    }
    
    // Try to split by spaces. The format should be exactly 3 tokens for arithmetic ops.
    const parts = trimmed.split(/\s+/);
    if (parts.length !== 3) return 'ERR';
    
    const op = parts[1];
    if (op !== '+' && op !== '-') return 'ERR';
    
    const left = parseDate(parts[0]);
    if (!left) return 'ERR';
    
    if (op === '+') {
        // Right side must be an integer
        const nStr = parts[2];
        if (!/^[+-]?\d+$/.test(nStr)) return 'ERR';
        const n = parseInt(nStr, 10);
        
        const serial = dateToSerial(left.year, left.month, left.day);
        const newSerial = serial + n;
        
        const result = serialToDate(newSerial);
        if (!result) return 'ERR';
        
        return formatDate(result.year, result.month, result.day);
    } else {
        // op === '-', right side must be a date
        const right = parseDate(parts[2]);
        if (!right) return 'ERR';
        
        const serial1 = dateToSerial(left.year, left.month, left.day);
        const serial2 = dateToSerial(right.year, right.month, right.day);
        const diff = serial1 - serial2;
        
        return String(diff);
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line: string) => {
    const result = processLine(line);
    console.log(result);
});

rl.on('close', () => {
    process.exit(0);
});

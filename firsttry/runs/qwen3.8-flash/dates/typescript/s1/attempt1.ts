import * as readline from 'readline';

// Proleptic Gregorian Calendar Arithmetic
// Dates range: 0001-01-01 to 9999-12-31

function isLeapYear(year: number): boolean {
    if (year % 4 !== 0) return false;
    if (year % 100 !== 0) return true;
    if (year % 400 !== 0) return false;
    return true;
}

function daysInMonth(year: number, month: number): number {
    const days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    if (month === 2 && isLeapYear(year)) {
        return 29;
    }
    return days[month - 1];
}

function isValidDate(year: number, month: number, day: number): boolean {
    if (year < 1 || year > 9999) return false;
    if (month < 1 || month > 12) return false;
    if (day < 1 || day > daysInMonth(year, month)) return false;
    return true;
}

// Convert date to days since epoch (0001-01-01 is day 0)
function dateToDays(year: number, month: number, day: number): number {
    let days = 0;
    // Add days for full years before current year
    for (let y = 1; y < year; y++) {
        days += isLeapYear(y) ? 366 : 365;
    }
    // Add days for full months in current year
    for (let m = 1; m < month; m++) {
        days += daysInMonth(year, m);
    }
    // Add days for current month
    days += day - 1;
    return days;
}

// Convert days since epoch to date
function daysToDate(days: number): { year: number; month: number; day: number } | null {
    if (days < 0) return null;
    
    let year = 1;
    let remaining = days;
    
    // Find the year
    while (true) {
        const daysInYear = isLeapYear(year) ? 366 : 365;
        if (remaining < daysInYear) {
            break;
        }
        remaining -= daysInYear;
        year++;
        if (year > 9999) return null;
    }
    
    if (year > 9999) return null;
    
    let month = 1;
    // Find the month
    while (true) {
        const dim = daysInMonth(year, month);
        if (remaining < dim) {
            break;
        }
        remaining -= dim;
        month++;
        if (month > 12) return null;
    }
    
    const day = remaining + 1;
    
    if (!isValidDate(year, month, day)) return null;
    
    return { year, month, day };
}

function formatDate(year: number, month: number, day: number): string {
    const yStr = String(year).padStart(4, '0');
    const mStr = String(month).padStart(2, '0');
    const dStr = String(day).padStart(2, '0');
    return `${yStr}-${mStr}-${dStr}`;
}

function parseDate(dateStr: string): { year: number; month: number; day: number } | null {
    const match = dateStr.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (!match) return null;
    const year = parseInt(match[1], 10);
    const month = parseInt(match[2], 10);
    const day = parseInt(match[3], 10);
    if (!isValidDate(year, month, day)) return null;
    return { year, month, day };
}

const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

function getWeekdayName(year: number, month: number, day: number): string {
    // 0001-01-01 was a Monday? Let's verify with known date.
    // Actually, we need to determine what weekday 0001-01-01 is in proleptic Gregorian.
    // Using Zeller's congruence or similar for proleptic Gregorian.
    // Alternatively, compute days since a known reference.
    // Known: 2024-01-01 is Monday.
    // Let's use the dateToDays function relative to 0001-01-01 and find offset.
    
    // We need to know the weekday of 0001-01-01.
    // In proleptic Gregorian calendar, January 1, 1 AD is considered Saturday by some conventions, 
    // but let's derive it from the problem statement example:
    // weekday 2024-01-01 -> Monday
    
    const targetDays = dateToDays(2024, 1, 1);
    // If 2024-01-01 is Monday (index 0 in our weekdays array), then:
    // (targetDays + offset) % 7 == 0
    // So offset = -targetDays mod 7
    
    const offset = (-targetDays % 7 + 7) % 7;
    
    const daysSinceEpoch = dateToDays(year, month, day);
    const weekdayIndex = (daysSinceEpoch + offset) % 7;
    
    return weekdays[weekdayIndex];
}

function processLine(line: string): string {
    const trimmed = line.trim();
    if (trimmed === '') return ''; // Skip blank lines, though task says non-blank input lines are queries
    
    const tokens = trimmed.split(' ');
    
    if (tokens.length === 0) return 'ERR';
    
    if (tokens[0] === 'weekday') {
        if (tokens.length !== 2) return 'ERR';
        const date = parseDate(tokens[1]);
        if (!date) return 'ERR';
        return getWeekdayName(date.year, date.month, date.day);
    }
    
    // Try parsing as D + N or D1 - D2
    if (tokens.length === 3) {
        const first = tokens[0];
        const op = tokens[1];
        const second = tokens[2];
        
        if (op === '+') {
            const date = parseDate(first);
            if (!date) return 'ERR';
            
            // Parse integer N
            if (!/^-?\d+$/.test(second)) return 'ERR';
            const n = parseInt(second, 10);
            
            const startDays = dateToDays(date.year, date.month, date.day);
            const endDays = startDays + n;
            
            const resultDate = daysToDate(endDays);
            if (!resultDate) return 'ERR';
            
            return formatDate(resultDate.year, resultDate.month, resultDate.day);
        } else if (op === '-') {
            const date1 = parseDate(first);
            const date2 = parseDate(second);
            if (!date1 || !date2) return 'ERR';
            
            const days1 = dateToDays(date1.year, date1.month, date1.day);
            const days2 = dateToDays(date2.year, date2.month, date2.day);
            
            return String(days1 - days2);
        } else {
            return 'ERR';
        }
    }
    
    return 'ERR';
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });
    
    const results: string[] = [];
    
    for await (const line of rl) {
        const result = processLine(line);
        if (result !== '') {
            results.push(result);
        }
    }
    
    for (const r of results) {
        console.log(r);
    }
    
    process.exit(0);
}

main().catch(() => {
    process.exit(0);
});

const readline = require('readline');

function isLeapYear(year) {
    if (year % 4 !== 0) return false;
    if (year % 100 !== 0) return true;
    if (year % 400 !== 0) return false;
    return true;
}

function daysInMonth(year, month) {
    const days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    if (month === 2 && isLeapYear(year)) return 29;
    return days[month - 1];
}

function isValidDate(year, month, day) {
    if (year < 1 || year > 9999) return false;
    if (month < 1 || month > 12) return false;
    if (day < 1 || day > daysInMonth(year, month)) return false;
    return true;
}

// Convert date to a serial number (days since some epoch)
// We use days since 0001-01-01 as day 1 for simplicity, but we need to handle negative offsets carefully.
// Actually, let's define a function that converts YYYY-MM-DD to an integer representing the number of days
// since a fixed reference point. Let's use 0001-01-01 as day 1.

function dateToSerial(year, month, day) {
    // Count days from year 1 to year-1
    let totalDays = 0;
    
    // Days in complete years before 'year'
    // For each year y from 1 to year-1:
    // Number of leap years up to and including year-1:
    // floor((year-1)/4) - floor((year-1)/100) + floor((year-1)/400)
    const y = year - 1;
    const leaps = Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400);
    const nonLeaps = y - leaps;
    totalDays = nonLeaps * 365 + leaps * 366;
    
    // Add days for months in current year before 'month'
    for (let m = 1; m < month; m++) {
        totalDays += daysInMonth(year, m);
    }
    
    // Add days for current month
    totalDays += day;
    
    return totalDays;
}

function serialToDate(serial) {
    // serial is days since 0001-01-01 where 0001-01-01 is day 1
    // Find year
    let year = 1;
    while (true) {
        const daysInThisYear = isLeapYear(year) ? 366 : 365;
        if (serial <= daysInThisYear) break;
        serial -= daysInThisYear;
        year++;
        if (year > 9999) return null; // Out of range
    }
    
    // Find month
    let month = 1;
    while (true) {
        const dim = daysInMonth(year, month);
        if (serial <= dim) break;
        serial -= dim;
        month++;
        if (month > 12) return null;
    }
    
    const day = serial;
    return { year, month, day };
}

function formatSerial(serial) {
    const d = serialToDate(serial);
    if (!d) return null;
    if (d.year < 1 || d.year > 9999) return null;
    if (!isValidDate(d.year, d.month, d.day)) return null;
    const yStr = String(d.year).padStart(4, '0');
    const mStr = String(d.month).padStart(2, '0');
    const ddStr = String(d.day).padStart(2, '0');
    return `${yStr}-${mStr}-${ddStr}`;
}

function parseDate(dateStr) {
    // Expected format: YYYY-MM-DD
    if (!/^\d{4}-\d{2}-\d{2}$/.test(dateStr)) return null;
    const parts = dateStr.split('-');
    const year = parseInt(parts[0], 10);
    const month = parseInt(parts[1], 10);
    const day = parseInt(parts[2], 10);
    if (!isValidDate(year, month, day)) return null;
    return { year, month, day };
}

function getWeekdayName(serial) {
    // 0001-01-01 was a Monday in proleptic Gregorian? 
    // Let's check: Jan 1, 1 AD (proleptic Gregorian) was a Monday.
    // Serial 1 corresponds to 0001-01-01.
    // Day of week: (serial - 1) % 7 gives offset from Monday.
    // 0 -> Monday, 1 -> Tuesday, ..., 6 -> Sunday
    const weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
    const index = ((serial - 1) % 7 + 7) % 7;
    return weekdays[index];
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    if (line.trim() === '') return; // Skip blank lines
    
    try {
        const trimmed = line.trim();
        
        // Check for weekday query
        if (trimmed.startsWith('weekday ')) {
            const datePart = trimmed.substring(8).trim();
            const parsed = parseDate(datePart);
            if (!parsed) {
                console.log('ERR');
                return;
            }
            const serial = dateToSerial(parsed.year, parsed.month, parsed.day);
            const result = formatSerial(serial);
            if (!result) {
                console.log('ERR');
                return;
            }
            const wd = getWeekdayName(serial);
            console.log(wd);
            return;
        }
        
        // Check for addition/subtraction queries
        // Format: D + N or D1 - D2
        // Tokens separated by single spaces
        
        const tokens = trimmed.split(' ');
        if (tokens.length !== 3) {
            console.log('ERR');
            return;
        }
        
        const firstToken = tokens[0];
        const operator = tokens[1];
        const secondToken = tokens[2];
        
        if (operator === '+') {
            // D + N
            const parsedDate = parseDate(firstToken);
            if (!parsedDate) {
                console.log('ERR');
                return;
            }
            
            // Parse N as integer
            if (!/^[+-]?\d+$/.test(secondToken)) {
                console.log('ERR');
                return;
            }
            const n = parseInt(secondToken, 10);
            if (isNaN(n)) {
                console.log('ERR');
                return;
            }
            
            const startSerial = dateToSerial(parsedDate.year, parsedDate.month, parsedDate.day);
            const endSerial = startSerial + n;
            
            if (endSerial < 1) {
                console.log('ERR');
                return;
            }
            
            const result = formatSerial(endSerial);
            if (!result) {
                console.log('ERR');
                return;
            }
            console.log(result);
        } else if (operator === '-') {
            // D1 - D2
            const parsedD1 = parseDate(firstToken);
            const parsedD2 = parseDate(secondToken);
            if (!parsedD1 || !parsedD2) {
                console.log('ERR');
                return;
            }
            
            const serial1 = dateToSerial(parsedD1.year, parsedD1.month, parsedD1.day);
            const serial2 = dateToSerial(parsedD2.year, parsedD2.month, parsedD2.day);
            
            const diff = serial1 - serial2;
            console.log(diff);
        } else {
            console.log('ERR');
        }
    } catch (e) {
        console.log('ERR');
    }
});

rl.on('close', () => {
    process.exit(0);
});

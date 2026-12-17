const fs = require('fs');

// Parse a date string YYYY-MM-DD into a {year, month, day} object
function parseDate(str) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(str)) return null;
    const [y, m, d] = str.split('-').map(Number);
    if (m < 1 || m > 12) return null;
    if (d < 1) return null;
    const maxDay = daysInMonth(y, m);
    if (d > maxDay) return null;
    return {year: y, month: m, day: d};
}

function daysInMonth(year, month) {
    if (month === 2) {
        return isLeapYear(year) ? 29 : 28;
    }
    return [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1];
}

function isLeapYear(year) {
    return (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
}

// Convert a date object to a serial day number (0001-01-01 = 1)
function dateToSerial({year, month, day}) {
    let serial = 0;
    for (let y = 1; y < year; y++) {
        serial += isLeapYear(y) ? 366 : 365;
    }
    for (let m = 1; m < month; m++) {
        serial += daysInMonth(year, m);
    }
    serial += day;
    return serial;
}

// Convert a serial day number back to a date object
function serialToDate(serial) {
    let year = 1, daysInYear = isLeapYear(year) ? 366 : 365;
    while (serial > daysInYear) {
        serial -= daysInYear;
        year++;
        daysInYear = isLeapYear(year) ? 366 : 365;
    }
    let month = 1;
    let daysInMonthVal = daysInMonth(year, month);
    while (serial > daysInMonthVal) {
        serial -= daysInMonthVal;
        month++;
        daysInMonthVal = daysInMonth(year, month);
    }
    return {year, month, day: serial};
}

function formatDate(date) {
    return `${String(date.year).padStart(4, '0')}-${String(date.month).padStart(2, '0')}-${String(date.day).padStart(2, '0')}`;
}

const weekdayNames = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

function processLine(line) {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length === 0) return null;

    // weekday D
    if (tokens[0] === 'weekday' && tokens.length === 2) {
        const date = parseDate(tokens[1]);
        if (!date) return 'ERR';
        const serial = dateToSerial(date);
        const weekdayIndex = (serial - 1) % 7; // 0001-01-01 is Monday (index 0)
        return weekdayNames[weekdayIndex];
    }

    // D + N
    if (tokens.length === 3 && tokens[1] === '+') {
        const date = parseDate(tokens[0]);
        if (!date) return 'ERR';
        const n = Number(tokens[2]);
        if (isNaN(n)) return 'ERR';
        const serial = dateToSerial(date) + n;
        if (serial < 1 || serial > 3652059) return 'ERR'; // 9999-12-31 serial
        const newDate = serialToDate(serial);
        return formatDate(newDate);
    }

    // D1 - D2
    if (tokens.length === 3 && tokens[1] === '-') {
        const date1 = parseDate(tokens[0]);
        const date2 = parseDate(tokens[2]);
        if (!date1 || !date2) return 'ERR';
        const serial1 = dateToSerial(date1);
        const serial2 = dateToSerial(date2);
        return String(serial1 - serial2);
    }

    return 'ERR';
}

function main() {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split('\n');
    for (const line of lines) {
        if (line.trim() === '') continue;
        const result = processLine(line);
        console.log(result !== null ? result : 'ERR');
    }
}

main();

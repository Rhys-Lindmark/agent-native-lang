const fs = require('fs');

function isValidDate(year, month, day) {
    if (year < 1 || year > 9999) return false;
    if (month < 1 || month > 12) return false;
    if (day < 1) return false;

    const daysInMonth = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

    if (month === 2 && isLeapYear(year)) {
        return day <= 29;
    }
    return day <= daysInMonth[month];
}

function isLeapYear(year) {
    if (year % 4 !== 0) return false;
    if (year % 100 !== 0) return true;
    return year % 400 === 0;
}

function parseDate(str) {
    const parts = str.split('-');
    if (parts.length !== 3) return null;
    const year = parseInt(parts[0], 10);
    const month = parseInt(parts[1], 10);
    const day = parseInt(parts[2], 10);
    if (isNaN(year) || isNaN(month) || isNaN(day)) return null;
    if (!isValidDate(year, month, day)) return null;
    return { year, month, day };
}

function dateToDays(date) {
    let days = 0;
    for (let y = 1; y < date.year; y++) {
        days += isLeapYear(y) ? 366 : 365;
    }
    for (let m = 1; m < date.month; m++) {
        days += daysInMonth(m, date.year);
    }
    days += date.day - 1;
    return days;
}

function daysInMonth(month, year) {
    if (month === 2 && isLeapYear(year)) return 29;
    const days = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    return days[month];
}

function daysToDate(days) {
    let year = 1;
    while (true) {
        const yearDays = isLeapYear(year) ? 366 : 365;
        if (days < yearDays) break;
        days -= yearDays;
        year++;
    }

    let month = 1;
    while (true) {
        const monthDays = daysInMonth(month, year);
        if (days < monthDays) break;
        days -= monthDays;
        month++;
    }

    const day = days + 1;
    return { year, month, day };
}

function formatDate(date) {
    return `${String(date.year).padStart(4, '0')}-${String(date.month).padStart(2, '0')}-${String(date.day).padStart(2, '0')}`;
}

function weekdayOf(date) {
    // 0001-01-01 was a Monday (proleptic Gregorian)
    const days = dateToDays(date);
    const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    return weekdays[days % 7];
}

function processQuery(line) {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length === 0) return 'ERR';

    if (tokens[0] === 'weekday') {
        if (tokens.length !== 2) return 'ERR';
        const date = parseDate(tokens[1]);
        if (!date) return 'ERR';
        return weekdayOf(date);
    }

    if (tokens.length === 3 && tokens[1] === '+') {
        const date = parseDate(tokens[0]);
        const n = parseInt(tokens[2], 10);
        if (isNaN(n) || !date) return 'ERR';
        const days = dateToDays(date) + n;
        if (days < 0 || days > 3652058) return 'ERR'; // 9999-12-31 is 3652058 days from 0001-01-01
        return formatDate(daysToDate(days));
    }

    if (tokens.length === 3 && tokens[1] === '-') {
        const date1 = parseDate(tokens[0]);
        const date2 = parseDate(tokens[2]);
        if (!date1 || !date2) return 'ERR';
        const days1 = dateToDays(date1);
        const days2 = dateToDays(date2);
        return String(days1 - days2);
    }

    return 'ERR';
}

const input = fs.readFileSync(0, 'utf-8');
const lines = input.split(/\r?\n/);
for (const line of lines) {
    if (line.trim() === '') continue;
    console.log(processQuery(line));
}

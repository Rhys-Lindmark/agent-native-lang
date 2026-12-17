"use strict";

const fs = require('fs');

/**
 * Proleptic Gregorian Calendar Implementation
 * Range: 0001-01-01 to 9999-12-31
 */

const DAYS_IN_MONTH = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

function isLeap(y) {
    return (y % 4 === 0 && y % 100 !== 0) || (y % 400 === 0);
}

function isValidDate(y, m, d) {
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    let maxD = DAYS_IN_MONTH[m];
    if (m === 2 && isLeap(y)) maxD = 29;
    return d >= 1 && d <= maxD;
}

// Convert date to absolute day number since 0000-12-31 (proleptic)
function dateToAbsDays(y, m, d) {
    let days = 0;
    // Full years
    days += (y - 1) * 365;
    days += Math.floor((y - 1) / 4);
    days -= Math.floor((y - 1) / 100);
    days += Math.floor((y - 1) / 400);
    
    // Full months in current year
    for (let i = 1; i < m; i++) {
        days += DAYS_IN_MONTH[i];
        if (i === 2 && isLeap(y)) days++;
    }
    
    days += d;
    return days;
}

// Convert absolute day number back to YYYY-MM-DD
function absDaysToDate(absDays) {
    // Estimate year
    let y = Math.floor(absDays / 365.2425) + 1;
    
    // Refine year
    let dY = dateToAbsDays(y, 1, 1);
    while (dY > absDays) {
        y--;
        dY = dateToAbsDays(y, 1, 1);
    }
    while (dateToAbsDays(y + 1, 1, 1) <= absDays) {
        y++;
        dY = dateToAbsDays(y, 1, 1);
    }

    let remainingDays = absDays - dY + 1;
    let m = 1;
    while (true) {
        let dim = DAYS_IN_MONTH[m];
        if (m === 2 && isLeap(y)) dim = 29;
        if (remainingDays <= dim) break;
        remainingDays -= dim;
        m++;
    }
    
    return { y, m, d: remainingDays };
}

function formatDate(y, m, d) {
    const pad = (n) => n.toString().padStart(2, '0');
    return `${y.toString().padStart(4, '0')}-${pad(m)}-${pad(d)}`;
}

function parseDate(s) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
    const [y, m, d] = s.split('-').map(Number);
    if (!isValidDate(y, m, d)) return null;
    return { y, m, d };
}

function processLine(line) {
    line = line.trim();
    if (!line) return null;

    const parts = line.split(' ');
    if (parts.length !== 3 && !(parts.length === 2 && parts[0] === 'weekday')) {
        return "ERR";
    }

    if (parts[0] === 'weekday') {
        const dateObj = parseDate(parts[1]);
        if (!dateObj) return "ERR";
        // 0001-01-01 is a Monday. 
        // dateToAbsDays(1,1,1) = 1.
        // (1 + 0) % 7 = 1 (Monday)
        const abs = dateToAbsDays(dateObj.y, dateObj.m, dateObj.d);
        return WEEKDAYS[abs % 7];
    }

    if (parts[1] === '+') {
        const dateObj = parseDate(parts[0]);
        const n = parseInt(parts[2], 10);
        if (!dateObj || isNaN(n)) return "ERR";
        
        const abs = dateToAbsDays(dateObj.y, dateObj.m, dateObj.d) + n;
        if (abs <= 0) return "ERR"; // Before 0001-01-01
        
        const res = absDaysToDate(abs);
        if (res.y > 9999) return "ERR";
        return formatDate(res.y, res.m, res.d);
    }

    if (parts[1] === '-') {
        const d1 = parseDate(parts[0]);
        const d2 = parseDate(parts[2]);
        if (!d1 || !d2) return "ERR";
        
        return dateToAbsDays(d1.y, d1.m, d1.d) - dateToAbsDays(d2.y, d2.m, d2.d);
    }

    return "ERR";
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    for (const line of lines) {
        const result = processLine(line);
        if (result !== null) {
            process.stdout.write(result + '\n');
        }
    }
}

main();

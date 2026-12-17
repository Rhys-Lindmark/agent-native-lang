const fs = require('fs');

/**
 * Proleptic Gregorian Calendar Logic
 * Range: 0001-01-01 to 9999-12-31
 */

function isLeap(y) {
    return (y % 4 === 0 && y % 100 !== 0) || (y % 400 === 0);
}

function daysInMonth(m, y) {
    if (m === 2) return isLeap(y) ? 29 : 28;
    if ([4, 6, 9, 11].includes(m)) return 30;
    return 31;
}

function isValidDate(y, m, d) {
    if (y < 1 || y > 9999) return false;
    if (m < 1 || m > 12) return false;
    if (d < 1 || d > daysInMonth(m, y)) return false;
    return true;
}

// Calculates total days since 0001-01-01
function dateToAbsoluteDays(y, m, d) {
    let prevYear = y - 1;
    // Days in previous years + leap days
    let days = prevYear * 365 + Math.floor(prevYear / 4) - Math.floor(prevYear / 100) + Math.floor(prevYear / 400);
    
    // Days in current year
    for (let i = 1; i < m; i++) {
        days += daysInMonth(i, y);
    }
    days += d;
    return days;
}

function absoluteDaysToDate(n) {
    if (n <= 0) return null; // Range starts at 0001-01-01

    // Estimate year
    let y = Math.floor(n / 365.2425);
    if (y === 0) y = 1;
    
    // Refine year
    while (dateToAbsoluteDays(y + 1, 1, 1) <= n) y++;
    while (dateToAbsoluteDays(y, 1, 1) > n) y--;

    let remainingDays = n - dateToAbsoluteDays(y, 1, 1) + 1;
    let m = 1;
    while (m <= 12 && remainingDays > daysInMonth(m, y)) {
        remainingDays -= daysInMonth(m, y);
        m++;
    }
    
    if (m > 12) return null;
    return { y, m, d: remainingDays };
}

function formatDate(dateObj) {
    const pad = (num) => String(num).padStart(2, '0');
    return `${String(dateObj.y).padStart(4, '0')}-${pad(dateObj.m)}-${pad(dateObj.d)}`;
}

function getWeekday(n) {
    const weekdays = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
    // 0001-01-01 was a Monday. 
    // (n % 7) where 1 is Monday, 0 is Sunday.
    return weekdays[n % 7];
}

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        line = line.trim();
        if (!line) continue;

        try {
            const parts = line.split(' ');
            if (parts.length !== 3 && !(parts.length === 2 && parts[0] === 'weekday')) {
                console.log("ERR");
                continue;
            }

            if (parts[0] === 'weekday') {
                const dateStr = parts[1];
                if (!/^\d{4}-\d{2}-\d{2}$/.test(dateStr)) {
                    console.log("ERR");
                    continue;
                }
                const [y, m, d] = dateStr.split('-').map(Number);
                if (!isValidDate(y, m, d)) {
                    console.log("ERR");
                } else {
                    console.log(getWeekday(dateToAbsoluteDays(y, m, d)));
                }
            } else if (parts.length === 3) {
                const d1Str = parts[0];
                const op = parts[1];
                const d2Str = parts[2];

                if (!/^\d{4}-\d{2}-\d{2}$/.test(d1Str)) {
                    console.log("ERR");
                    continue;
                }
                const [y1, m1, d1] = d1Str.split('-').map(Number);
                if (!isValidDate(y1, m1, d1)) {
                    console.log("ERR");
                    continue;
                }

                if (op === '+') {
                    const n = parseInt(d2Str, 10);
                    if (isNaN(n)) {
                        console.log("ERR");
                        continue;
                    }
                    const absDays = dateToAbsoluteDays(y1, m1, d1) + n;
                    const resultDate = absoluteDaysToDate(absDays);
                    if (!resultDate || resultDate.y > 9999) {
                        console.log("ERR");
                    } else {
                        console.log(formatDate(resultDate));
                    }
                } else if (op === '-') {
                    if (!/^\d{4}-\d{2}-\d{2}$/.test(d2Str)) {
                        console.log("ERR");
                        continue;
                    }
                    const [y2, m2, d2] = d2Str.split('-').map(Number);
                    if (!isValidDate(y2, m2, d2)) {
                        console.log("ERR");
                        continue;
                    }
                    console.log(dateToAbsoluteDays(y1, m1, d1) - dateToAbsoluteDays(y2, m2, d2));
                } else {
                    console.log("ERR");
                }
            } else {
                console.log("ERR");
            }
        } catch (e) {
            console.log("ERR");
        }
    }
}

solve();

// Compile with: tsc --strict --target es2022 --module nodenext
// Run with: node dist/index.js

import { createInterface } from 'node:readline/promises';
import { stdin as input, stdout as output } from 'node:process';

const rl = createInterface({ input, output });

function isLeapYear(year: number): boolean {
    return year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
}

function daysInMonth(year: number, month: number): number {
    switch (month) {
        case 2: return isLeapYear(year) ? 29 : 28;
        case 4: case 6: case 9: case 11: return 30;
        default: return 31;
    }
}

function parseDate(s: string): [number, number, number] | null {
    const parts = s.split('-');
    if (parts.length !== 3) return null;
    const [yStr, mStr, dStr] = parts;
    const year = parseInt(yStr, 10);
    const month = parseInt(mStr, 10);
    const day = parseInt(dStr, 10);
    if (
        isNaN(year) || isNaN(month) || isNaN(day) ||
        year < 1 || year > 9999 ||
        month < 1 || month > 12 ||
        day < 1 || day > daysInMonth(year, month)
    ) return null;
    return [year, month, day];
}

function formatDate([y, m, d]: [number, number, number]): string {
    return `${y.toString().padStart(4, '0')}-${m.toString().padStart(2, '0')}-${d.toString().padStart(2, '0')}`;
}

function dateToDays([y, m, d]: [number, number, number]): number {
    let total = 0;
    for (let year = 1; year < y; year++) {
        total += isLeapYear(year) ? 366 : 365;
    }
    for (let month = 1; month < m; month++) {
        total += daysInMonth(y, month);
    }
    total += d - 1;
    return total;
}

function daysToDate(days: number): [number, number, number] | null {
    if (days < 0 || days >= 3652059) return null; // 9999-12-31 is 3652058 days from 0001-01-01
    let year = 1;
    let daysLeft = days;
    while (true) {
        const daysInYear = isLeapYear(year) ? 366 : 365;
        if (daysLeft < daysInYear) break;
        daysLeft -= daysInYear;
        year++;
    }
    let month = 1;
    while (true) {
        const daysInMonthVal = daysInMonth(year, month);
        if (daysLeft < daysInMonthVal) break;
        daysLeft -= daysInMonthVal;
        month++;
    }
    const day = daysLeft + 1;
    return [year, month, day];
}

function addDays([y, m, d]: [number, number, number], n: number): [number, number, number] | null {
    const totalDays = dateToDays([y, m, d]) + n;
    return daysToDate(totalDays);
}

function daysBetween([y1, m1, d1]: [number, number, number], [y2, m2, d2]: [number, number, number]): number {
    return dateToDays([y1, m1, d1]) - dateToDays([y2, m2, d2]);
}

function weekday([y, m, d]: [number, number, number]): string {
    const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    const totalDays = dateToDays([y, m, d]);
    return days[totalDays % 7];
}

async function processInput(): Promise<void> {
    for await (const line of rl) {
        const tokens = line.trim().split(/\s+/);
        if (tokens.length === 0) continue;

        if (tokens.length === 3 && tokens[1] === '+') {
            const date = parseDate(tokens[0]);
            const n = parseInt(tokens[2], 10);
            if (date === null || isNaN(n)) {
                console.log('ERR');
                continue;
            }
            const result = addDays(date, n);
            if (result === null) {
                console.log('ERR');
                continue;
            }
            console.log(formatDate(result));
        } else if (tokens.length === 3 && tokens[1] === '-') {
            const d1 = parseDate(tokens[0]);
            const d2 = parseDate(tokens[2]);
            if (d1 === null || d2 === null) {
                console.log('ERR');
                continue;
            }
            const result = daysBetween(d1, d2);
            console.log(result.toString());
        } else if (tokens.length === 2 && tokens[0] === 'weekday') {
            const date = parseDate(tokens[1]);
            if (date === null) {
                console.log('ERR');
                continue;
            }
            console.log(weekday(date));
        } else {
            console.log('ERR');
        }
    }
}

processInput()
    .then(() => rl.close())
    .catch(err => {
        console.error(err);
        process.exit(1);
    });

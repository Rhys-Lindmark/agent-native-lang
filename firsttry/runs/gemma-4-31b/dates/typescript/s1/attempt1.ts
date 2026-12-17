import * as readline from 'node:readline';

/**
 * Proleptic Gregorian Calendar Arithmetic
 * Range: 0001-01-01 to 9999-12-31
 */

const DAYS_IN_MONTH = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

function isLeap(year: number): boolean {
    return (year % 4 === 0 && year % 100 !== 0) || (year % 400 === 0);
}

function isValidDate(y: number, m: number, d: number): boolean {
    if (y < 1 || y > 9999 || m < 1 || m > 12 || d < 1) return false;
    let maxD = DAYS_IN_MONTH[m];
    if (m === 2 && isLeap(y)) maxD = 29;
    return d <= maxD;
}

/**
 * Converts a date to the number of days since 0001-01-01.
 * 0001-01-01 is day 0.
 */
function dateToAbsDays(y: number, m: number, d: number): number {
    let total = 0;
    // Years
    let prevYear = y - 1;
    total += prevYear * 365 + Math.floor(prevYear / 4) - Math.floor(prevYear / 100) + Math.floor(prevYear / 400);
    
    // Months
    for (let i = 1; i < m; i++) {
        total += DAYS_IN_MONTH[i];
        if (i === 2 && isLeap(y)) total++;
    }
    
    // Days
    total += d - 1;
    return total;
}

/**
 * Converts absolute days back to YYYY-MM-DD.
 */
function absDaysToDate(absDays: number): string | null {
    if (absDays < 0) return null;

    // Estimate year
    let y = Math.floor(absDays / 365.2425) + 1;
    if (y < 1) y = 1;
    
    // Refine year
    while (dateToAbsDays(y + 1, 1, 1) <= absDays) y++;
    while (dateToAbsDays(y, 1, 1) > absDays) y--;

    let remainingDays = absDays - dateToAbsDays(y, 1, 1);
    let m = 1;
    while (true) {
        let dim = DAYS_IN_MONTH[m];
        if (m === 2 && isLeap(y)) dim = 29;
        if (remainingDays < dim) break;
        remainingDays -= dim;
        m++;
    }
    
    const d = remainingDays + 1;
    if (y > 9999) return null;
    
    return `${y.toString().padStart(4, '0')}-${m.toString().padStart(2, '0')}-${d.toString().padStart(2, '0')}`;
}

function parseDate(s: string): {y: number, m: number, d: number} | null {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return null;
    const [yS, mS, dS] = s.split('-');
    const y = parseInt(yS, 10);
    const m = parseInt(mS, 10);
    const d = parseInt(dS, 10);
    if (!isValidDate(y, m, d)) return null;
    return {y, m, d};
}

function solve() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    rl.on('line', (line) => {
        const trimmed = line.trim();
        if (!trimmed) return;

        const parts = trimmed.split(' ');
        
        try {
            if (parts.length === 3 && parts[1] === '+') {
                // D + N
                const d1 = parseDate(parts[0]);
                const n = parseInt(parts[2], 10);
                if (!d1 || isNaN(n)) {
                    process.stdout.write("ERR\n");
                } else {
                    const abs = dateToAbsDays(d1.y, d1.m, d1.d) + n;
                    const res = absDaysToDate(abs);
                    process.stdout.write(res ? res + "\n" : "ERR\n");
                }
            } else if (parts.length === 3 && parts[1] === '-') {
                // D1 - D2
                const d1 = parseDate(parts[0]);
                const d2 = parseDate(parts[2]);
                if (!d1 || !d2) {
                    process.stdout.write("ERR\n");
                } else {
                    const diff = dateToAbsDays(d1.y, d1.m, d1.d) - dateToAbsDays(d2.y, d2.m, d2.d);
                    process.stdout.write(diff + "\n");
                }
            } else if (parts.length === 2 && parts[0] === 'weekday') {
                // weekday D
                const d = parseDate(parts[1]);
                if (!d) {
                    process.stdout.write("ERR\n");
                } else {
                    const abs = dateToAbsDays(d.y, d.m, d.d);
                    // 0001-01-01 was a Monday.
                    // (abs + 1) % 7: 0=Sun, 1=Mon...
                    const dayIdx = (abs + 1) % 7;
                    process.stdout.write(WEEKDAYS[dayIdx] + "\n");
                }
            } else {
                process.stdout.write("ERR\n");
            }
        } catch (e) {
            process.stdout.write("ERR\n");
        }
    });
}

solve();

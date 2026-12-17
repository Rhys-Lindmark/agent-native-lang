import * as readline from 'node:readline';

/**
 * Proleptic Gregorian Calendar Arithmetic
 * Range: 0001-01-01 to 9999-12-31
 */

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

function isLeap(y: number): boolean {
    return (y % 4 === 0 && y % 100 !== 0) || (y % 400 === 0);
}

function daysInMonth(m: number, y: number): number {
    const days = [31, isLeap(y) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
    return days[m - 1];
}

/**
 * Converts YYYY-MM-DD to absolute days since 0001-01-01 (which is day 1)
 */
function dateToAbsDays(y: number, m: number, d: number): number {
    let days = 0;
    // Years before y
    const prevYear = y - 1;
    days += prevYear * 365 + Math.floor(prevYear / 4) - Math.floor(prevYear / 100) + Math.floor(prevYear / 400);
    
    // Months in current year
    for (let i = 1; i < m; i++) {
        days += daysInMonth(i, y);
    }
    
    days += d;
    return days;
}

/**
 * Converts absolute days back to YYYY-MM-DD
 */
function absDaysToDate(absDays: number): string | null {
    if (absDays < 1) return null; // Before 0001-01-01

    // Estimate year
    let y = Math.floor(absDays / 365.2425);
    if (y === 0) y = 1;
    
    // Refine year
    while (dateToAbsDays(y + 1, 1, 1) <= absDays) y++;
    while (dateToAbsDays(y, 1, 1) > absDays) y--;

    let remainingDays = absDays - dateToAbsDays(y, 1, 1) + 1;
    let m = 1;
    while (m <= 12 && remainingDays > daysInMonth(m, y)) {
        remainingDays -= daysInMonth(m, y);
        m++;
    }

    if (m > 12) return null;

    const dateStr = `${y.toString().padStart(4, '0')}-${m.toString().padStart(2, '0')}-${remainingDays.toString().padStart(2, '0')}`;
    if (y > 9999) return null;
    return dateStr;
}

function validateDate(dateStr: string): {y: number, m: number, d: number} | null {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(dateStr)) return null;
    const [ys, ms, ds] = dateStr.split('-');
    const y = parseInt(ys, 10);
    const m = parseInt(ms, 10);
    const d = parseInt(ds, 10);

    if (y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 || d > daysInMonth(m, y)) {
        return null;
    }
    return {y, m, d};
}

function solve() {
    rl.on('line', (line) => {
        const trimmed = line.trim();
        if (!trimmed) return;

        const parts = trimmed.split(' ');
        
        try {
            if (parts.length === 3 && parts[1] === '+') {
                // D + N
                const date = validateDate(parts[0]);
                const n = parseInt(parts[2], 10);
                if (!date || isNaN(n)) {
                    process.stdout.write('ERR\n');
                } else {
                    const abs = dateToAbsDays(date.y, date.m, date.d) + n;
                    const res = absDaysToDate(abs);
                    process.stdout.write((res || 'ERR') + '\n');
                }
            } else if (parts.length === 3 && parts[1] === '-') {
                // D1 - D2
                const d1 = validateDate(parts[0]);
                const d2 = validateDate(parts[2]);
                if (!d1 || !d2) {
                    process.stdout.write('ERR\n');
                } else {
                    const diff = dateToAbsDays(d1.y, d1.m, d1.d) - dateToAbsDays(d2.y, d2.m, d2.d);
                    process.stdout.write(diff + '\n');
                }
            } else if (parts.length === 2 && parts[0] === 'weekday') {
                // weekday D
                const date = validateDate(parts[1]);
                if (!date) {
                    process.stdout.write('ERR\n');
                } else {
                    const abs = dateToAbsDays(date.y, date.m, date.d);
                    // 0001-01-01 was a Monday. 
                    // (abs - 1) % 7: 0=Mon, 1=Tue, ..., 6=Sun
                    const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
                    process.stdout.write(weekdays[(abs - 1) % 7] + '\n');
                }
            } else {
                process.stdout.write('ERR\n');
            }
        } catch (e) {
            process.stdout.write('ERR\n');
        }
    });
}

solve();

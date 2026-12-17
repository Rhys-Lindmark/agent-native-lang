import { createInterface } from 'node:readline/promises';
import { stdin as input, stdout as output } from 'node:process';

async function main(): Promise<void> {
    const rl = createInterface({ input, output });
    try {
        const nLine = await rl.question('');
        const n = parseInt(nLine.trim(), 10);
        if (isNaN(n) || n < 0 || n > 100000) {
            process.exit(1);
        }

        const intervals: [number, number][] = [];
        for (let i = 0; i < n; i++) {
            const line = await rl.question('');
            const parts = line.trim().split(/\s+/).map(Number);
            if (parts.length !== 2 || parts.some(isNaN)) {
                process.exit(1);
            }
            const [a, b] = parts;
            if (a > b) {
                process.exit(1);
            }
            intervals.push([a, b]);
        }

        if (intervals.length === 0) {
            rl.close();
            return;
        }

        intervals.sort(([a1, b1], [a2, b2]) => a1 !== a2 ? a1 - a2 : b1 - b2);

        const merged: [number, number][] = [];
        let [currentStart, currentEnd] = intervals[0];

        for (const [start, end] of intervals.slice(1)) {
            if (start <= currentEnd + 1) {
                currentEnd = Math.max(currentEnd, end);
            } else {
                merged.push([currentStart, currentEnd]);
                currentStart = start;
                currentEnd = end;
            }
        }
        merged.push([currentStart, currentEnd]);

        for (const [start, end] of merged) {
            output.write(`${start} ${end}\n`);
        }
    } catch {
        process.exit(1);
    } finally {
        rl.close();
    }
}

main();

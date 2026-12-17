import { stdin, stdout } from 'node:process';
import * as readline from 'node:readline';

type Interval = [number, number];

function mergeIntervals(intervals: Interval[]): Interval[] {
    if (intervals.length === 0) return [];

    // Sort intervals by start value
    intervals.sort((a, b) => a[0] - b[0]);

    const merged: Interval[] = [intervals[0]];

    for (let i = 1; i < intervals.length; i++) {
        const last = merged[merged.length - 1];
        const current = intervals[i];

        // Check if current interval overlaps or is adjacent to the last merged interval
        if (current[0] <= last[1] + 1) {
            // Merge them
            last[1] = Math.max(last[1], current[1]);
        } else {
            merged.push(current);
        }
    }

    return merged;
}

async function main(): Promise<void> {
    const rl = readline.createInterface({
        input: stdin,
        output: stdout,
        terminal: false
    });

    let n = 0;
    let lineCount = 0;
    const intervals: Interval[] = [];

    for await (const line of rl) {
        lineCount++;

        if (lineCount === 1) {
            n = parseInt(line.trim(), 10);
            if (isNaN(n) || n < 0 || n > 100000) {
                console.error('ERR');
                process.exit(0);
            }
            continue;
        }

        if (lineCount > n + 1) {
            // Shouldn't happen with proper input, but just in case
            continue;
        }

        const parts = line.trim().split(/\s+/);
        if (parts.length !== 2) {
            console.error('ERR');
            process.exit(0);
        }

        const a = parseInt(parts[0], 10);
        const b = parseInt(parts[1], 10);

        if (isNaN(a) || isNaN(b) || a > b) {
            console.error('ERR');
            process.exit(0);
        }

        intervals.push([a, b]);
    }

    const merged = mergeIntervals(intervals);

    for (const [start, end] of merged) {
        console.log(`${start} ${end}`);
    }
}

main().catch(err => {
    console.error('ERR');
    process.exit(0);
});

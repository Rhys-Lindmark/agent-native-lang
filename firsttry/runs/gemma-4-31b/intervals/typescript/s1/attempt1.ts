import * as fs from 'node:fs';

/**
 * The problem asks to merge closed integer intervals.
 * Intervals overlap or are adjacent if the gap between them is 0 or less.
 * For integers, [1, 2] and [3, 4] are adjacent because there is no integer between 2 and 3.
 * This means if interval A is [startA, endA] and interval B is [startB, endB],
 * and startB <= endA + 1, they should be merged.
 */

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function nextString(): string | null {
        while (offset < input.length && input[offset] <= 32) {
            offset++;
        }
        if (offset >= input.length) return null;
        let start = offset;
        while (offset < input.length && input[offset] > 32) {
            offset++;
        }
        return input.slice(start, offset).toString();
    }

    function nextInt(): number | null {
        const s = nextString();
        if (s === null) return null;
        return parseInt(s, 10);
    }

    const n = nextInt();
    if (n === null || n <= 0) {
        return;
    }

    const intervals: [number, number][] = [];
    for (let i = 0; i < n; i++) {
        const a = nextInt();
        const b = nextInt();
        if (a === null || b === null) break;
        intervals.push([a, b]);
    }

    // Sort intervals by start point
    intervals.sort((a, b) => a[0] - b[0]);

    const merged: [number, number][] = [];
    if (intervals.length > 0) {
        let [currentStart, currentEnd] = intervals[0];

        for (let i = 1; i < intervals.length; i++) {
            const [nextStart, nextEnd] = intervals[i];

            // Merge if overlapping or adjacent: nextStart <= currentEnd + 1
            if (nextStart <= currentEnd + 1) {
                currentEnd = Math.max(currentEnd, nextEnd);
            } else {
                merged.push([currentStart, currentEnd]);
                currentStart = nextStart;
                currentEnd = nextEnd;
            }
        }
        merged.push([currentStart, currentEnd]);
    }

    let output = "";
    for (const [s, e] of merged) {
        output += `${s} ${e}\n`;
        // To prevent massive string allocations for very large N, 
        // we print in chunks if the string gets too long.
        if (output.length > 16384) {
            process.stdout.write(output);
            output = "";
        }
    }
    process.stdout.write(output);
}

solve();

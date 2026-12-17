import * as fs from 'node:fs';

/**
 * The problem asks to merge closed integer intervals [a, b].
 * Intervals overlap or are adjacent if there is no integer between them.
 * This means [1, 2] and [3, 4] merge because the gap is 0 integers.
 * In terms of coordinates, [a, b] and [c, d] merge if max(a, c) <= min(b, d) + 1.
 */

function solve(): void {
    // Read all input from stdin synchronously
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\s+/);
    
    let cursor = 0;
    // Skip potential leading whitespace/empty strings
    while (cursor < lines.length && lines[cursor] === "") {
        cursor++;
    }

    if (cursor >= lines.length) return;

    const n = parseInt(lines[cursor++], 10);
    if (isNaN(n) || n <= 0) return;

    const intervals: [number, number][] = [];

    for (let i = 0; i < n; i++) {
        const a = parseInt(lines[cursor++], 10);
        const b = parseInt(lines[cursor++], 10);
        if (!isNaN(a) && !isNaN(b)) {
            intervals.push([a, b]);
        }
    }

    // Sort intervals by start point
    intervals.sort((x, y) => x[0] - y[0]);

    if (intervals.length === 0) return;

    const merged: [number, number][] = [];
    let currentStart = intervals[0][0];
    let currentEnd = intervals[0][1];

    for (let i = 1; i < intervals.length; i++) {
        const [nextStart, nextEnd] = intervals[i];

        // Merge if the next interval starts within the current interval 
        // or is exactly one integer after (adjacent).
        // Condition: nextStart <= currentEnd + 1
        if (nextStart <= currentEnd + 1) {
            currentEnd = Math.max(currentEnd, nextEnd);
        } else {
            merged.push([currentStart, currentEnd]);
            currentStart = nextStart;
            currentEnd = nextEnd;
        }
    }
    
    // Push the last remaining interval
    merged.push([currentStart, currentEnd]);

    // Print result to stdout
    let output = "";
    for (const [start, end] of merged) {
        output += `${start} ${end}\n`;
    }
    process.stdout.write(output);
}

// Run the solver
try {
    solve();
} catch (e) {
    // The prompt specifies to exit with status 0 even on error
    process.exit(0);
}

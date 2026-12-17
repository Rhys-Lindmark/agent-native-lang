"use strict";

const fs = require('fs');

/**
 * The task requires reading a list of closed integer intervals and merging those 
 * that overlap or are adjacent (e.g., [1, 2] and [3, 4] merge to [1, 4]).
 * This means if the gap between the end of one interval and the start of the next 
 * is <= 1, they merge.
 */

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function readString() {
        while (offset < input.length && input[offset] <= 32) offset++;
        if (offset >= input.length) return null;
        let start = offset;
        while (offset < input.length && input[offset] > 32) offset++;
        return input.slice(start, offset).toString();
    }

    const nStr = readString();
    if (nStr === null) return;
    const n = parseInt(nStr, 10);

    if (n === 0) return;

    const intervals = [];
    for (let i = 0; i < n; i++) {
        const a = parseInt(readString(), 10);
        const b = parseInt(readString(), 10);
        intervals.push([a, b]);
    }

    // Sort intervals by start point
    intervals.sort((a, b) => a[0] - b[0]);

    const merged = [];
    if (intervals.length > 0) {
        let currentStart = intervals[0][0];
        let currentEnd = intervals[0][1];

        for (let i = 1; i < intervals.length; i++) {
            const nextStart = intervals[i][0];
            const nextEnd = intervals[i][1];

            // Rule: Merge if overlap OR adjacent.
            // Adjacent means nextStart is currentEnd + 1.
            // So merge if nextStart <= currentEnd + 1.
            if (nextStart <= currentEnd + 1) {
                currentEnd = Math.max(currentEnd, nextEnd);
            } else {
                merged.push(`${currentStart} ${currentEnd}`);
                currentStart = nextStart;
                currentEnd = nextEnd;
            }
        }
        merged.push(`${currentStart} ${currentEnd}`);
    }

    process.stdout.write(merged.join('\n') + (merged.length > 0 ? '\n' : ''));
}

solve();

"use strict";

const fs = require('fs');

/**
 * The problem asks to merge closed integer intervals.
 * Two intervals [a, b] and [c, d] merge if they overlap OR are adjacent.
 * In integer terms, [1, 2] and [3, 4] are adjacent because there is no 
 * integer between 2 and 3. Thus, they merge if max(a, c) <= min(b, d) + 1.
 */

function solve() {
    const input = fs.readFileSync(0);
    let offset = 0;

    function nextString() {
        while (offset < input.length && input[offset] <= 32) offset++;
        if (offset >= input.length) return null;
        let start = offset;
        while (offset < input.length && input[offset] > 32) offset++;
        return input.slice(start, offset).toString();
    }

    function nextInt() {
        const s = nextString();
        if (s === null) return null;
        return parseInt(s, 10);
    }

    const n = nextInt();
    if (n === null) return;
    if (n === 0) return;

    const intervals = [];
    for (let i = 0; i < n; i++) {
        const a = nextInt();
        const b = nextInt();
        if (a !== null && b !== null) {
            intervals.push([a, b]);
        }
    }

    // 1. Sort intervals by start point
    intervals.sort((a, b) => a[0] - b[0]);

    const merged = [];
    if (intervals.length > 0) {
        let currentStart = intervals[0][0];
        let currentEnd = intervals[0][1];

        for (let i = 1; i < intervals.length; i++) {
            const nextStart = intervals[i][0];
            const nextEnd = intervals[i][1];

            // Because they are closed integer intervals, 
            // they merge if the next start is <= current end + 1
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

import * as readline from 'readline';

interface Interval {
    start: number;
    end: number;
}

function mergeIntervals(intervals: Interval[]): Interval[] {
    if (intervals.length === 0) {
        return [];
    }

    // Sort by start, then by end
    intervals.sort((a, b) => {
        if (a.start !== b.start) {
            return a.start - b.start;
        }
        return a.end - b.end;
    });

    const merged: Interval[] = [];
    let current = intervals[0];

    for (let i = 1; i < intervals.length; i++) {
        const next = intervals[i];
        
        // Check if they overlap or are adjacent
        // Adjacent means: current.end + 1 >= next.start
        // Overlap means: current.end >= next.start
        // Combined condition for merging: next.start <= current.end + 1
        if (next.start <= current.end + 1) {
            // Merge them
            current.end = Math.max(current.end, next.end);
        } else {
            // Push the current interval and move to the next
            merged.push(current);
            current = next;
        }
    }
    
    // Push the last interval
    merged.push(current);

    return merged;
}

async function main(): Promise<void> {
    const rl = readline.createInterface({
        input: process.stdin,
        output: undefined,
        terminal: false
    });

    const lines: string[] = [];
    
    for await (const line of rl) {
        lines.push(line);
    }

    if (lines.length === 0) {
        return;
    }

    const nStr = lines[0].trim();
    const n = parseInt(nStr, 10);

    if (isNaN(n)) {
        console.log("ERR");
        return;
    }

    if (n === 0) {
        return;
    }

    const intervals: Interval[] = [];
    
    for (let i = 1; i <= n; i++) {
        if (i >= lines.length) {
            break;
        }
        const line = lines[i].trim();
        if (!line) continue;
        
        const parts = line.split(/\s+/);
        if (parts.length < 2) {
            continue;
        }
        
        const a = parseInt(parts[0], 10);
        const b = parseInt(parts[1], 10);
        
        if (!isNaN(a) && !isNaN(b)) {
            intervals.push({ start: a, end: b });
        }
    }

    const merged = mergeIntervals(intervals);

    for (const interval of merged) {
        console.log(`${interval.start} ${interval.end}`);
    }
}

main().catch(() => {
    console.log("ERR");
});

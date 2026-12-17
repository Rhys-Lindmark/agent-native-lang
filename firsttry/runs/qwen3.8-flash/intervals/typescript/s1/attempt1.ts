import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    if (input.length === 0) {
        return;
    }

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) {
        return;
    }

    const nStr = lines[0].trim();
    let n: number;
    try {
        n = parseInt(nStr, 10);
    } catch {
        console.log('ERR');
        process.exit(0);
    }

    if (isNaN(n) || n < 0) {
        console.log('ERR');
        process.exit(0);
    }

    if (n === 0) {
        return;
    }

    // Read intervals
    const intervals: Array<[number, number]> = [];
    for (let i = 1; i <= n && i < lines.length; i++) {
        const line = lines[i].trim();
        if (line === '') continue;
        
        const parts = line.split(/\s+/);
        if (parts.length < 2) {
            console.log('ERR');
            process.exit(0);
        }
        
        const a = parseInt(parts[0], 10);
        const b = parseInt(parts[1], 10);
        
        if (isNaN(a) || isNaN(b)) {
            console.log('ERR');
            process.exit(0);
        }
        
        if (a > b) {
            console.log('ERR');
            process.exit(0);
        }
        
        intervals.push([a, b]);
    }

    // Check if we got enough intervals
    if (intervals.length !== n) {
        console.log('ERR');
        process.exit(0);
    }

    // Sort by start, then by end
    intervals.sort((x, y) => {
        if (x[0] !== y[0]) {
            return x[0] - y[0];
        }
        return x[1] - y[1];
    });

    // Merge overlapping or adjacent intervals
    const merged: Array<[number, number]> = [];
    
    if (intervals.length === 0) {
        return;
    }

    let currentStart = intervals[0][0];
    let currentEnd = intervals[0][1];

    for (let i = 1; i < intervals.length; i++) {
        const [start, end] = intervals[i];
        
        // If the next interval overlaps or is adjacent to the current one
        // Adjacent means currentEnd + 1 >= start, which simplifies to start <= currentEnd + 1
        if (start <= currentEnd + 1) {
            // Extend the current interval
            if (end > currentEnd) {
                currentEnd = end;
            }
        } else {
            // Push the current interval and start a new one
            merged.push([currentStart, currentEnd]);
            currentStart = start;
            currentEnd = end;
        }
    }
    
    // Don't forget the last interval
    merged.push([currentStart, currentEnd]);

    // Output
    const outputLines: string[] = [];
    for (const [a, b] of merged) {
        outputLines.push(`${a} ${b}`);
    }
    
    process.stdout.write(outputLines.join('\n') + '\n');
}

main();

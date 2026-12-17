const fs = require('fs');

function main() {
    let data;
    try {
        data = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.exit(0);
    }

    const lines = data.split(/\r?\n/).filter(line => line.trim() !== '');
    
    if (lines.length === 0) {
        process.exit(0);
    }

    const n = parseInt(lines[0], 10);
    
    if (isNaN(n) || n < 0) {
        // Invalid input, but we should exit with status 0
        process.exit(0);
    }

    if (n === 0) {
        process.exit(0);
    }

    const intervals = [];
    for (let i = 1; i <= n && i < lines.length; i++) {
        const parts = lines[i].trim().split(/\s+/);
        if (parts.length >= 2) {
            const a = parseInt(parts[0], 10);
            const b = parseInt(parts[1], 10);
            if (!isNaN(a) && !isNaN(b)) {
                intervals.push([a, b]);
            }
        }
    }

    // Sort by start, then by end
    intervals.sort((x, y) => {
        if (x[0] !== y[0]) return x[0] - y[0];
        return x[1] - y[1];
    });

    const merged = [];
    if (intervals.length > 0) {
        let currentStart = intervals[0][0];
        let currentEnd = intervals[0][1];

        for (let i = 1; i < intervals.length; i++) {
            const [start, end] = intervals[i];
            
            // Check if overlapping or adjacent
            // Adjacent means: currentEnd + 1 >= start
            // Overlapping means: start <= currentEnd
            // Combined condition for merging: start <= currentEnd + 1
            if (start <= currentEnd + 1) {
                // Merge
                if (end > currentEnd) {
                    currentEnd = end;
                }
            } else {
                // No merge, push current and start new
                merged.push([currentStart, currentEnd]);
                currentStart = start;
                currentEnd = end;
            }
        }
        merged.push([currentStart, currentEnd]);
    }

    const output = merged.map(([a, b]) => `${a} ${b}`).join('\n');
    if (output) {
        console.log(output);
    }

    process.exit(0);
}

main();

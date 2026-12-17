const fs = require('fs');

function main() {
    let data;
    try {
        data = fs.readFileSync('/dev/stdin', 'utf8');
    } catch (e) {
        console.log('ERR');
        process.exit(0);
    }

    const lines = data.split(/\r?\n/).filter(line => line.trim() !== '');
    
    if (lines.length === 0) {
        return;
    }

    const n = parseInt(lines[0], 10);
    
    if (isNaN(n)) {
        console.log('ERR');
        process.exit(0);
    }

    if (n === 0) {
        return;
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
        if (x[0] !== y[0]) {
            return x[0] - y[0];
        }
        return x[1] - y[1];
    });

    const merged = [];
    if (intervals.length > 0) {
        let currentStart = intervals[0][0];
        let currentEnd = intervals[0][1];

        for (let i = 1; i < intervals.length; i++) {
            const [start, end] = intervals[i];
            
            // Check if overlapping or adjacent
            // Adjacent means previous end + 1 == current start
            // Overlapping means current start <= previous end
            // Combined: current start <= previous end + 1
            if (start <= currentEnd + 1) {
                // Merge
                if (end > currentEnd) {
                    currentEnd = end;
                }
            } else {
                // Push the current merged interval
                merged.push([currentStart, currentEnd]);
                currentStart = start;
                currentEnd = end;
            }
        }
        // Push the last interval
        merged.push([currentStart, currentEnd]);
    }

    const output = merged.map(interval => `${interval[0]} ${interval[1]}`).join('\n');
    if (output) {
        console.log(output);
    }
}

main();
process.exit(0);

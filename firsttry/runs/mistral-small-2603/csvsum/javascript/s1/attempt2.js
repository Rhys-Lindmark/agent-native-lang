const fs = require('fs');

function parseCSV(input) {
    const lines = input.split('\n');
    if (lines.length === 0) return null;

    // Parse header - must be first line
    const headerLine = lines[0].trim();
    if (!headerLine) return null;

    // Split on first space only
    const spaceIndex = headerLine.indexOf(' ');
    if (spaceIndex === -1) return null;

    const G = headerLine.substring(0, spaceIndex);
    const V = headerLine.substring(spaceIndex + 1).trim();
    if (!G || !V) return null;

    // Validate header
    if (G === V) return null;

    // Process data lines (starting from line 1)
    const groups = new Map();
    for (let i = 1; i < lines.length; i++) {
        let line = lines[i];
        if (line.trim() === '') continue; // Skip empty lines

        // Parse CSV line
        const parsed = parseCSVLine(line);
        if (!parsed || parsed.length !== 2) return null;

        const [group, valueStr] = parsed;
        const value = parseInt(valueStr, 10);
        if (isNaN(value)) return null;

        if (!groups.has(group)) {
            groups.set(group, 0);
        }
        groups.set(group, groups.get(group) + value);
    }

    return { G, V, groups };
}

function parseCSVLine(line) {
    const result = [];
    let current = '';
    let inQuotes = false;
    let i = 0;

    while (i < line.length) {
        const c = line[i];

        if (inQuotes) {
            if (c === '"') {
                // Check for escaped quote
                if (i + 1 < line.length && line[i + 1] === '"') {
                    current += '"';
                    i += 2;
                } else {
                    inQuotes = false;
                    i++;
                    // After closing quote must be comma, newline, or end
                    if (i < line.length && line[i] !== ',' && line[i] !== '\n') {
                        return null;
                    }
                }
            } else {
                current += c;
                i++;
            }
        } else {
            if (c === '"') {
                // Quote must be at start of field
                if (current.length > 0) return null;
                inQuotes = true;
                i++;
            } else if (c === ',') {
                result.push(current);
                current = '';
                i++;
            } else if (c === '\n') {
                result.push(current);
                return result;
            } else {
                current += c;
                i++;
            }
        }
    }

    // Add the last field
    result.push(current);
    return result;
}

function main() {
    let input = '';
    process.stdin.on('data', (chunk) => {
        input += chunk;
    });

    process.stdin.on('end', () => {
        try {
            const parsed = parseCSV(input);
            if (!parsed) {
                process.stdout.write('ERR\n');
                process.exit(0);
            }

            const { groups } = parsed;
            if (groups.size === 0) {
                process.exit(0);
            }

            const sortedGroups = Array.from(groups.entries()).sort((a, b) => {
                return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0;
            });

            for (const [group, sum] of sortedGroups) {
                process.stdout.write(`${group}\t${sum}\n`);
            }
        } catch (e) {
            process.stdout.write('ERR\n');
        }
        process.exit(0);
    });
}

main();

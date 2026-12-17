const fs = require('fs');

function parseCSV(input) {
    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return { headers: [], records: [] };

    // Parse headers
    const headerLine = lines[0];
    const headers = [];
    let inQuote = false;
    let current = '';
    let i = 0;

    while (i < headerLine.length) {
        const c = headerLine[i];

        if (c === '"') {
            if (inQuote) {
                if (i + 1 < headerLine.length && headerLine[i + 1] === '"') {
                    current += '"';
                    i += 2;
                    continue;
                } else {
                    inQuote = false;
                    i++;
                    if (i < headerLine.length && headerLine[i] !== ',' && headerLine[i] !== ' ') {
                        return null; // Invalid quote
                    }
                }
            } else {
                inQuote = true;
                i++;
            }
        } else if (c === ',' && !inQuote) {
            headers.push(current.trim());
            current = '';
            i++;
        } else {
            current += c;
            i++;
        }
    }

    if (inQuote) return null; // Unclosed quote
    headers.push(current.trim());

    // Check for duplicate headers
    if (new Set(headers).size !== headers.length) return null;

    // Parse records
    const records = [];
    for (let j = 1; j < lines.length; j++) {
        const line = lines[j];
        if (line === '') continue;

        const fields = [];
        inQuote = false;
        current = '';
        let k = 0;

        while (k < line.length) {
            const c = line[k];

            if (c === '"') {
                if (inQuote) {
                    if (k + 1 < line.length && line[k + 1] === '"') {
                        current += '"';
                        k += 2;
                        continue;
                    } else {
                        inQuote = false;
                        k++;
                        if (k < line.length && line[k] !== ',' && line[k] !== '\r') {
                            return null; // Invalid quote
                        }
                    }
                } else {
                    inQuote = true;
                    k++;
                }
            } else if (c === ',' && !inQuote) {
                fields.push(current);
                current = '';
                k++;
            } else {
                current += c;
                k++;
            }
        }

        if (inQuote) return null; // Unclosed quote
        fields.push(current);

        // Skip empty records (all fields empty)
        if (fields.every(f => f === '')) continue;

        if (fields.length !== headers.length) return null;

        records.push(fields);
    }

    return { headers, records };
}

function main() {
    let input = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', chunk => input += chunk);
    process.stdin.on('end', () => {
        try {
            const parsed = parseCSV(input);
            if (!parsed) {
                console.log('ERR');
                process.exit(0);
            }

            const { headers, records } = parsed;

            // Parse first line to get G and V
            const firstLine = input.split(/\r?\n/)[0];
            const parts = firstLine.split(',');
            if (parts.length !== 2) {
                console.log('ERR');
                process.exit(0);
            }

            const groupCol = parts[0].trim();
            const valueCol = parts[1].trim();

            const groupColIndex = headers.indexOf(groupCol);
            const valueColIndex = headers.indexOf(valueCol);

            if (groupColIndex === -1 || valueColIndex === -1) {
                console.log('ERR');
                process.exit(0);
            }

            const sums = {};
            for (const record of records) {
                const group = record[groupColIndex];
                const valueStr = record[valueColIndex];

                if (!/^-?\d+$/.test(valueStr)) {
                    console.log('ERR');
                    process.exit(0);
                }

                const value = parseInt(valueStr, 10);
                sums[group] = (sums[group] || 0) + value;
            }

            const sortedGroups = Object.keys(sums).sort();
            for (const group of sortedGroups) {
                console.log(`${group}\t${sums[group]}`);
            }
        } catch (e) {
            console.log('ERR');
        }
        process.exit(0);
    });
}

main();

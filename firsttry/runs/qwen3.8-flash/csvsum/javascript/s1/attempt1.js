const fs = require('fs');

function parseCSV(input) {
    const records = [];
    let i = 0;
    const n = input.length;

    while (i < n) {
        // Start parsing a record
        const fields = [];
        let fieldStart = i;

        while (true) {
            // Parse one field starting at position 'fieldStart'
            if (input[fieldStart] === '"') {
                // Quoted field
                let j = fieldStart + 1;
                let content = '';
                let closed = false;
                while (j < n) {
                    if (input[j] === '"') {
                        if (j + 1 < n && input[j + 1] === '"') {
                            content += '"';
                            j += 2;
                        } else {
                            // Closing quote
                            closed = true;
                            j++; // move past the closing quote
                            break;
                        }
                    } else {
                        content += input[j];
                        j++;
                    }
                }
                if (!closed) {
                    return null; // Unclosed quote
                }
                // After closing quote, must be comma, newline, or end of input
                if (j < n && input[j] !== ',' && input[j] !== '\n') {
                    return null; // Invalid character after closing quote
                }
                fields.push(content);
                if (j >= n) {
                    // End of input
                    i = j;
                    break;
                } else if (input[j] === ',') {
                    fieldStart = j + 1;
                    continue;
                } else if (input[j] === '\n') {
                    // End of record
                    i = j + 1;
                    break;
                }
            } else {
                // Unquoted field
                let j = fieldStart;
                let content = '';
                while (j < n && input[j] !== ',' && input[j] !== '\n') {
                    if (input[j] === '"') {
                        // Quote inside unquoted field is invalid
                        return null;
                    }
                    content += input[j];
                    j++;
                }
                fields.push(content);
                if (j >= n) {
                    // End of input
                    i = j;
                    break;
                } else if (input[j] === ',') {
                    fieldStart = j + 1;
                    continue;
                } else if (input[j] === '\n') {
                    // End of record
                    i = j + 1;
                    break;
                }
            }
        }

        records.push(fields);
    }

    return records;
}

function main() {
    const input = fs.readFileSync(0, 'utf8');

    // First line: G V separated by space
    const firstNewline = input.indexOf('\n');
    let headerLine;
    let csvContent;

    if (firstNewline === -1) {
        headerLine = input;
        csvContent = '';
    } else {
        headerLine = input.substring(0, firstNewline);
        csvContent = input.substring(firstNewline + 1);
    }

    const parts = headerLine.split(' ');
    if (parts.length !== 2) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    const groupName = parts[0];
    const valueName = parts[1];

    // Parse CSV
    const records = parseCSV(csvContent);
    if (records === null) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    if (records.length === 0) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    const header = records[0];

    // Check distinctness of header names
    const headerSet = new Set(header);
    if (headerSet.size !== header.length) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    // Find indices of group and value columns
    const groupIdx = header.indexOf(groupName);
    const valueIdx = header.indexOf(valueName);

    if (groupIdx === -1 || valueIdx === -1) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    const numFields = header.length;
    const sums = new Map();

    for (let r = 1; r < records.length; r++) {
        const record = records[r];

        // Skip empty lines: a record that is a single empty field
        if (record.length === 1 && record[0] === '') {
            continue;
        }

        // Every other record must have as many fields as the header
        if (record.length !== numFields) {
            process.stdout.write('ERR\n');
            process.exit(0);
        }

        const gVal = record[groupIdx];
        const vStr = record[valueIdx];

        // V field must be an integer: optional '-', then digits
        if (!/^-?\d+$/.test(vStr)) {
            process.stdout.write('ERR\n');
            process.exit(0);
        }

        const vNum = parseInt(vStr, 10);

        if (sums.has(gVal)) {
            sums.set(gVal, sums.get(gVal) + vNum);
        } else {
            sums.set(gVal, vNum);
        }
    }

    // Sort by group value in ascending byte order
    const sortedKeys = Array.from(sums.keys()).sort((a, b) => {
        // Compare byte-wise (UTF-8 encoding)
        const bufA = Buffer.from(a, 'utf8');
        const bufB = Buffer.from(b, 'utf8');
        const minLen = Math.min(bufA.length, bufB.length);
        for (let i = 0; i < minLen; i++) {
            if (bufA[i] !== bufB[i]) {
                return bufA[i] - bufB[i];
            }
        }
        return bufA.length - bufB.length;
    });

    if (sortedKeys.length === 0) {
        // No data records
        process.exit(0);
    }

    const outputLines = sortedKeys.map(key => `${key}\t${sums.get(key)}`);
    process.stdout.write(outputLines.join('\n') + '\n');
    process.exit(0);
}

main();

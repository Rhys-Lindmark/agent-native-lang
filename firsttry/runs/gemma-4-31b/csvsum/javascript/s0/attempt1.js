const fs = require('fs');

/**
 * Parses a CSV line/stream according to the specific rules:
 * - Quoted fields start with " and end with ".
 * - "" inside quoted fields represents a single ".
 * - Unquoted fields cannot contain ".
 * - Newlines are allowed inside quoted fields.
 */
function parseCSV(input) {
    const records = [];
    let currentRecord = [];
    let currentField = '';
    let inQuotes = false;
    let i = 0;

    while (i < input.length) {
        const char = input[i];
        const nextChar = input[i + 1];

        if (inQuotes) {
            if (char === '"') {
                if (nextChar === '"') {
                    currentField += '"';
                    i += 2;
                    continue;
                } else {
                    inQuotes = false;
                    // Closing quote must be followed by comma, newline or EOF
                    if (nextChar !== undefined && nextChar !== ',' && nextChar !== '\n' && nextChar !== '\r') {
                        return null; // Invalid
                    }
                }
            } else {
                currentField += char;
            }
        } else {
            if (char === '"') {
                if (currentField.length > 0) return null; // Quote must be at start
                inQuotes = true;
            } else if (char === ',') {
                currentRecord.push(currentField);
                currentField = '';
            } else if (char === '\n' || char === '\r') {
                if (char === '\r' && nextChar === '\n') i++;
                
                if (currentField !== '' || currentRecord.length > 0) {
                    currentRecord.push(currentField);
                    records.push(currentRecord);
                    currentRecord = [];
                    currentField = '';
                }
                // Handle empty lines as skipped records (handled by the logic above)
            } else {
                currentField += char;
            }
        }
        i++;
    }

    if (inQuotes) return null; // Unclosed quote

    if (currentField !== '' || currentRecord.length > 0) {
        currentRecord.push(currentField);
        records.push(currentRecord);
    }

    return records;
}

function solve() {
    let inputData = '';
    try {
        inputData = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.exit(0);
    }

    if (!inputData) return;

    const lines = inputData.split(/\r?\n/);
    if (lines.length === 0) return;

    const firstLine = lines[0];
    const headerConfig = firstLine.trim().split(' ');
    if (headerConfig.length !== 2) {
        console.log('ERR');
        return;
    }

    const [groupColName, valueColName] = headerConfig;
    
    // Remove the first line from the CSV content
    const csvContent = inputData.substring(firstLine.length + 1);
    const records = parseCSV(csvContent);

    if (records === null || records.length === 0) {
        // If the CSV parsing failed or there's no header, it's an error
        // However, the prompt says "Print nothing if there are no data records"
        // but the header is required.
        if (records === null) {
            console.log('ERR');
            return;
        }
        return;
    }

    const header = records[0];
    const groupIdx = header.indexOf(groupColName);
    const valueIdx = header.indexOf(valueColName);

    if (groupIdx === -1 || valueIdx === -1) {
        console.log('ERR');
        return;
    }

    // Header names must be distinct
    if (new Set(header).size !== header.length) {
        console.log('ERR');
        return;
    }

    const sums = new Map();
    const dataRecords = records.slice(1);

    for (const row of dataRecords) {
        // Skip empty records (single empty field)
        if (row.length === 1 && row[0] === '') continue;

        if (row.length !== header.length) {
            console.log('ERR');
            return;
        }

        const groupVal = row[groupIdx];
        const valStr = row[valueIdx];

        // Validate V is an integer (optional -, then digits)
        if (!/^-?\d+$/.test(valStr)) {
            console.log('ERR');
            return;
        }

        const valNum = parseInt(valStr, 10);
        sums.set(groupVal, (sums.get(groupVal) || 0) + valNum);
    }

    const sortedGroups = Array.from(sums.keys()).sort();
    for (const group of sortedGroups) {
        process.stdout.write(`${group}\t${sums.get(group)}\n`);
    }
}

solve();

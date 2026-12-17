const fs = require('fs');

/**
 * Parses CSV according to the specified rules.
 * Handles quoted fields, escaped quotes, and newlines within quotes.
 */
function parseCSV(data) {
    const rows = [];
    let currentRow = [];
    let currentField = '';
    let inQuotes = false;
    let i = 0;

    while (i < data.length) {
        const char = data[i];
        const nextChar = data[i + 1];

        if (inQuotes) {
            if (char === '"') {
                if (nextChar === '"') {
                    currentField += '"';
                    i++;
                } else {
                    inQuotes = false;
                }
            } else {
                currentField += char;
            }
        } else {
            if (char === '"') {
                // Quote must be at the start of the field
                if (currentField.length > 0) return null; 
                inQuotes = true;
            } else if (char === ',') {
                currentRow.push(currentField);
                currentField = '';
            } else if (char === '\n') {
                currentRow.push(currentField);
                rows.push(currentRow);
                currentRow = [];
                currentField = '';
            } else if (char === '\r') {
                // Handle CRLF: treat \r as part of the newline sequence
                if (nextChar === '\n') {
                    currentRow.push(currentField);
                    rows.push(currentRow);
                    currentRow = [];
                    currentField = '';
                    i++;
                } else {
                    currentField += char;
                }
            } else {
                currentField += char;
            }
        }
        i++;
    }

    // Handle trailing data
    if (inQuotes) return null; // Unclosed quote
    if (currentRow.length > 0 || currentField !== '') {
        currentRow.push(currentField);
        rows.push(currentRow);
    }

    return rows;
}

function solve() {
    let input = '';
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }

    if (!input) return;

    const lines = input.split(/\r?\n/);
    const configLine = lines[0];
    if (!configLine) return;

    const [groupColName, valueColName] = configLine.split(' ');
    if (!groupColName || !valueColName) {
        process.stdout.write('ERR\n');
        return;
    }

    // The CSV data starts after the first line (which is the config)
    // We need to handle the fact that the first line was split by \n, 
    // but the CSV itself might contain \n in quotes.
    const firstNewlineIdx = input.indexOf('\n');
    const csvPart = input.slice(firstNewlineIdx + 1).replace(/^\r?\n/, ''); 
    // Note: The prompt says "The rest of stdin is CSV text". 
    // If the first line is "G V", the CSV starts immediately after that line's newline.
    
    // To be precise, let's re-read from the first newline.
    const actualCsvData = input.substring(input.indexOf('\n') + 1);
    const rows = parseCSV(actualCsvData);

    if (!rows) {
        process.stdout.write('ERR\n');
        return;
    }

    // Skip empty records (single empty field)
    const filteredRows = rows.filter(row => !(row.length === 1 && row[0] === ''));
    if (filteredRows.length === 0) return;

    const header = filteredRows[0];
    const gIdx = header.indexOf(groupColName);
    const vIdx = header.indexOf(valueColName);

    // Header validation: must include G and V, and names must be distinct
    if (gIdx === -1 || vIdx === -1 || gIdx === vIdx) {
        process.stdout.write('ERR\n');
        return;
    }
    if (new Set(header).size !== header.length) {
        process.stdout.write('ERR\n');
        return;
    }

    const sums = {};
    const dataRows = filteredRows.slice(1);

    for (const row of dataRows) {
        if (row.length !== header.length) {
            process.stdout.write('ERR\n');
            return;
        }

        const gVal = row[gIdx];
        const vStr = row[vIdx];

        // Validate V is an integer: optional -, then digits
        if (!/^-?\d+$/.test(vStr)) {
            process.stdout.write('ERR\n');
            return;
        }

        const vVal = parseInt(vStr, 10);
        sums[gVal] = (sums[gVal] || 0) + vVal;
    }

    const sortedGroups = Object.keys(sums).sort();
    for (const group of sortedGroups) {
        process.stdout.write(`${group}\t${sums[group]}\n`);
    }
}

solve();

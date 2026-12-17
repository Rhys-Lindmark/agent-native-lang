import * as fs from 'node:fs';

/**
 * CSV Parser and Aggregator
 * Compiles with: tsc --strict --target es2022 --module nodenext
 * Runs with: node <output.js>
 */

function parseCsvLine(input: string, startPos: number, state: { pos: number }): string[] | null {
    const fields: string[] = [];
    let currentField = "";
    let i = startPos;

    while (true) {
        if (i >= input.length) {
            fields.push(currentField);
            state.pos = i;
            return fields;
        }

        const char = input[i];

        if (char === '"' && currentField === "") {
            // Quoted field
            i++;
            let closed = false;
            while (i < input.length) {
                if (input[i] === '"') {
                    if (i + 1 < input.length && input[i + 1] === '"') {
                        currentField += '"';
                        i += 2;
                    } else {
                        closed = true;
                        i++;
                        break;
                    }
                } else {
                    currentField += input[i];
                    i++;
                }
            }
            if (!closed) return null; // Unclosed quote
            if (i < input.length && input[i] !== ',' && input[i] !== '\n' && input[i] !== '\r') {
                return null; // Quote not followed by delimiter
            }
            if (i < input.length && input[i] === ',') {
                fields.push(currentField);
                currentField = "";
                i++;
            } else {
                fields.push(currentField);
                state.pos = i;
                return fields;
            }
        } else {
            // Unquoted field
            if (char === '"') return null; // Quote inside unquoted field
            if (char === ',') {
                fields.push(currentField);
                currentField = "";
                i++;
            } else if (char === '\n' || char === '\r') {
                fields.push(currentField);
                state.pos = i;
                return fields;
            } else {
                currentField += char;
                i++;
            }
        }
    }
}

function main() {
    let input = "";
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }

    if (!input) return;

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    const configLine = lines[0];
    const configParts = configLine.split(' ');
    if (configParts.length !== 2) {
        process.stdout.write("ERR\n");
        return;
    }
    const [groupColName, valColName] = configParts;

    // We need to handle the CSV part. Since CSV records can span multiple lines
    // via quotes, we can't simply split by \n. We process the remaining string.
    const csvContent = input.substring(configLine.length + 1); // +1 for the newline after config
    if (!csvContent && lines.length === 1) return;

    const state = { pos: 0 };
    const records: string[][] = [];
    
    // To handle the "split by newline" logic while respecting quotes:
    // We iterate through the csvContent and extract records.
    let currentPos = 0;
    const rawContent = csvContent.replace(/\r\n/g, '\n');
    const totalLen = rawContent.length;
    const parseState = { pos: 0 };

    while (parseState.pos < totalLen) {
        // Skip empty lines (single empty field)
        if (rawContent[parseState.pos] === '\n') {
            parseState.pos++;
            continue;
        }

        const row = parseCsvLine(rawContent, parseState.pos, parseState);
        if (row === null) {
            process.stdout.write("ERR\n");
            return;
        }
        
        // Handle the case where a record is just an empty line (skipped)
        if (row.length === 1 && row[0] === "") {
            // skip
        } else {
            records.push(row);
        }

        if (parseState.pos < totalLen && rawContent[parseState.pos] === '\n') {
            parseState.pos++;
        }
    }

    if (records.length === 0) return;

    const header = records[0];
    const gIdx = header.indexOf(groupColName);
    const vIdx = header.indexOf(valColName);

    if (gIdx === -1 || vIdx === -1) {
        process.stdout.write("ERR\n");
        return;
    }

    // Check distinct headers
    const seenHeaders = new Set(header);
    if (seenHeaders.size !== header.length) {
        process.stdout.write("ERR\n");
        return;
    }

    const sums = new Map<string, bigint>();
    for (let i = 1; i < records.length; i++) {
        const row = records[i];
        if (row.length !== header.length) {
            process.stdout.write("ERR\n");
            return;
        }

        const gVal = row[gIdx];
        const vStr = row[vIdx];

        // Validate integer: optional -, then digits. No whitespace.
        if (!/^-?\d+$/.test(vStr)) {
            process.stdout.write("ERR\n");
            return;
        }

        const vNum = BigInt(vStr);
        sums.set(gVal, (sums.get(gVal) || 0n) + vNum);
    }

    const sortedGroups = Array.from(sums.keys()).sort();
    for (const group of sortedGroups) {
        process.stdout.write(`${group}\t${sums.get(group)?.toString()}\n`);
    }
}

main();

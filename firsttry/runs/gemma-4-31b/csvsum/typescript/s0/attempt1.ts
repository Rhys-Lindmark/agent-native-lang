import * as fs from 'node:fs';

/**
 * CSV Parser implementation based on the provided rules.
 */
function parseCsv(input: string): string[][] {
    const records: string[][] = [];
    let i = 0;
    const len = input.length;

    while (i < len) {
        const record: string[] = [];
        let fieldStarted = false;
        let currentField = "";

        while (i < len) {
            if (!fieldStarted) {
                if (i >= len) break;
                if (input[i] === '"') {
                    // Quoted field
                    i++;
                    while (true) {
                        if (i >= len) throw new Error("Unclosed quote");
                        if (input[i] === '"') {
                            if (i + 1 < len && input[i + 1] === '"') {
                                currentField += '"';
                                i += 2;
                            } else {
                                i++;
                                break;
                            }
                        } else {
                            currentField += input[i];
                            i++;
                        }
                    }
                    // Closing quote must be followed by comma, newline or EOF
                    if (i < len && input[i] !== ',' && input[i] !== '\n' && input[i] !== '\r') {
                        throw new Error("Invalid quote placement");
                    }
                    fieldStarted = true;
                } else {
                    // Unquoted field
                    while (i < len && input[i] !== ',' && input[i] !== '\n' && input[i] !== '\r') {
                        if (input[i] === '"') throw new Error("Quote in unquoted field");
                        currentField += input[i];
                        i++;
                    }
                    fieldStarted = true;
                }
            } else {
                // We are at the end of a field
                if (i < len && input[i] === ',') {
                    record.push(currentField);
                    currentField = "";
                    i++;
                    fieldStarted = false;
                } else if (i < len && (input[i] === '\n' || input[i] === '\r')) {
                    // End of record
                    if (input[i] === '\r' && i + 1 < len && input[i + 1] === '\n') i++;
                    i++;
                    record.push(currentField);
                    return { records: [...records, record], nextIndex: i }; 
                } else {
                    // This part is technically handled by the inner while loops
                    i++;
                }
            }
        }
        // Handle end of input
        if (fieldStarted) record.push(currentField);
        records.push(record);
        return { records, nextIndex: len };
    }
    return { records, nextIndex: len };
}

// Wrapper to handle the record-by-record loop manually since the logic above 
// needs to be integrated into a single stream-like process for the specific CSV rules.
function tokenizeCsv(text: string): string[][] {
    const result: string[][] = [];
    let pos = 0;
    while (pos < text.length) {
        const row: string[] = [];
        let rowEmpty = true;
        while (pos < text.length) {
            let field = "";
            if (text[pos] === '"') {
                pos++;
                while (true) {
                    if (pos >= text.length) throw new Error("ERR");
                    if (text[pos] === '"') {
                        if (pos + 1 < text.length && text[pos + 1] === '"') {
                            field += '"';
                            pos += 2;
                        } else {
                            pos++;
                            break;
                        }
                    } else {
                        field += text[pos];
                        pos++;
                    }
                }
                if (pos < text.length && text[pos] !== ',' && text[pos] !== '\n' && text[pos] !== '\r') {
                    throw new Error("ERR");
                }
            } else {
                while (pos < text.length && text[pos] !== ',' && text[pos] !== '\n' && text[pos] !== '\r') {
                    if (text[pos] === '"') throw new Error("ERR");
                    field += text[pos];
                    pos++;
                }
            }
            row.push(field);
            rowEmpty = false;
            if (pos < text.length && text[pos] === ',') {
                pos++;
                if (pos === text.length) row.push(""); // trailing comma
            } else {
                break;
            }
        }
        
        if (row.length > 0 && (row.length > 1 || row[0] !== "")) {
            result.push(row);
        }
        
        if (pos < text.length && (text[pos] === '\n' || text[pos] === '\r')) {
            if (text[pos] === '\r' && pos + 1 < text.length && text[pos + 1] === '\n') pos++;
            pos++;
        }
    }
    return result;
}

function main() {
    let input = "";
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.exit(0);
    }

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    const firstLine = lines[0].trim();
    if (!firstLine) {
        console.log("ERR");
        return;
    }

    const [gColName, vColName] = firstLine.split(' ');
    if (!gColName || !vColName) {
        console.log("ERR");
        return;
    }

    // Extract CSV part (everything after the first newline)
    const csvContent = input.substring(input.indexOf('\n') + 1);
    let dataRows: string[][];
    try {
        dataRows = tokenizeCsv(csvContent);
    } catch (e) {
        console.log("ERR");
        return;
    }

    if (dataRows.length === 0) return;

    const header = dataRows[0];
    const gIdx = header.indexOf(gColName);
    const vIdx = header.indexOf(vColName);

    if (gIdx === -1 || vIdx === -1) {
        console.log("ERR");
        return;
    }

    // Check distinct headers
    const uniqueHeaders = new Set(header);
    if (uniqueHeaders.size !== header.length) {
        console.log("ERR");
        return;
    }

    const sums = new Map<string, number>();

    for (let i = 1; i < dataRows.length; i++) {
        const row = dataRows[i];
        if (row.length !== header.length) {
            console.log("ERR");
            return;
        }

        const gVal = row[gIdx];
        const vStr = row[vIdx];

        // Validate V is an integer: optional -, then digits
        if (!/^-?\d+$/.test(vStr)) {
            console.log("ERR");
            return;
        }

        const vVal = parseInt(vStr, 10);
        sums.set(gVal, (sums.get(gVal) || 0) + vVal);
    }

    const sortedGroups = Array.from(sums.keys()).sort();
    for (const group of sortedGroups) {
        process.stdout.write(`${group}\t${sums.get(group)}\n`);
    }
}

main();

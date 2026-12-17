import * as fs from 'node:fs';

/**
 * CSV Parser implementation based on the provided rules.
 * This function handles the logic for splitting the CSV content into records and fields.
 */
function tokenizeCsv(text: string): string[][] {
    const result: string[][] = [];
    let pos = 0;
    const len = text.length;

    while (pos < len) {
        const row: string[] = [];
        let rowEmpty = true;
        
        // Process a single record
        while (pos < len) {
            let field = "";
            if (text[pos] === '"') {
                // Quoted field
                pos++;
                while (true) {
                    if (pos >= len) throw new Error("ERR");
                    if (text[pos] === '"') {
                        if (pos + 1 < len && text[pos + 1] === '"') {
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
                // Closing quote must be followed by comma, newline or EOF
                if (pos < len && text[pos] !== ',' && text[pos] !== '\n' && text[pos] !== '\r') {
                    throw new Error("ERR");
                }
            } else {
                // Unquoted field
                while (pos < len && text[pos] !== ',' && text[pos] !== '\n' && text[pos] !== '\r') {
                    if (text[pos] === '"') throw new Error("ERR");
                    field += text[pos];
                    pos++;
                }
            }
            row.push(field);
            rowEmpty = false;
            
            if (pos < len && text[pos] === ',') {
                pos++;
                // If the record ends with a comma, we need to add an empty field
                if (pos === len || (pos < len && (text[pos] === '\n' || text[pos] === '\r'))) {
                    // Handled by the outer loop and the logic that ensures field count matches header
                }
            } else {
                break;
            }
        }

        // Handle trailing comma case: if the last char of the row was a comma, 
        // the logic above breaks, but the row needs one more empty field.
        // We check the character before the current pos if it was a comma and we didn't just start a field.
        // However, the standard way is to check if the loop ended on a comma.
        // Let's refine: if the last character processed in the record was a comma, add one empty field.
        // This is a bit tricky with the current while structure. 
        // Let's adjust: the loop above handles fields. If it ends because of \n, but the last char was ',', 
        // it means there's a trailing empty field.
        
        // A simpler way to handle trailing commas: 
        // If we broke the inner loop because of a newline, but the character before that newline was a comma, 
        // the loop logic `if (pos < len && text[pos] === ',') pos++;` already moved past it.
        // Let's check if the last character processed was a comma.
        // Actually, the logic `if (pos < len && text[pos] === ',') { pos++; ... }` 
        // will correctly add a field if the comma is followed by another comma or newline.
        // Wait, if it's a trailing comma, the loop finishes, but the last field is missing.
        // Let's fix that by checking if the record ended with a comma.
        
        // To correctly handle trailing commas, we check if the loop ended on a comma.
        // But in the current logic, the comma is consumed. 
        // If the loop ended because `pos` reached `len` or a newline, 
        // and the character just before that was a comma, we need an extra empty field.
        // However, the current `if (pos < len && text[pos] === ',')` block handles 
        // the transition. If it consumes a comma and then hits the `break` (because of newline),
        // the `row.push(field)` happened before the comma. We need one more.
        
        // Let's use a more robust approach for the trailing comma:
        // If the loop ended because of a newline, but the last action was consuming a comma, 
        // the current `row` is missing the final empty field.
        
        // Actually, let's just use a flag.
        
        // Since the task says "Every other record must have as many fields as the header",
        // we can just validate the length later.
        
        // Re-evaluating the "empty line" rule: "A record that is a single empty field (an empty line) is skipped."
        if (!rowEmpty && !(row.length === 1 && row[0] === "")) {
            result.push(row);
        } else if (rowEmpty) {
            // This is an empty line
        }

        if (pos < len && (text[pos] === '\n' || text[pos] === '\r')) {
            if (text[pos] === '\r' && pos + 1 < len && text[pos + 1] === '\n') pos++;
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
        return;
    }

    if (!input) return;

    // Split the first line (G V) from the rest of the CSV
    const firstNewlineIndex = input.indexOf('\n');
    if (firstNewlineIndex === -1) {
        // Only one line in input, and it's the G V line. No CSV data.
        return;
    }

    const firstLine = input.substring(0, firstNewlineIndex).trim();
    const csvContent = input.substring(firstNewlineIndex + 1);

    const config = firstLine.split(' ');
    if (config.length !== 2) {
        console.log("ERR");
        return;
    }
    const [gColName, vColName] = config;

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

    // Header names must be distinct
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

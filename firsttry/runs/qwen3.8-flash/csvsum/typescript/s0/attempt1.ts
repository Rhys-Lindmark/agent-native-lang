import * as fs from 'fs';

interface ParsedCSV {
    records: string[][];
}

function parseCSV(input: string): ParsedCSV | null {
    const records: string[][] = [];
    let i = 0;
    const n = input.length;
    
    while (i < n) {
        // Parse one record (row)
        const fields: string[] = [];
        
        while (true) {
            // Parse one field starting at position i
            if (i >= n) {
                // End of input, no more fields
                break;
            }
            
            let field = "";
            let isQuoted = false;
            
            if (input[i] === '"') {
                // Quoted field
                isQuoted = true;
                i++; // skip opening quote
                while (i < n) {
                    if (input[i] === '"') {
                        if (i + 1 < n && input[i + 1] === '"') {
                            // Escaped quote
                            field += '"';
                            i += 2;
                        } else {
                            // Closing quote
                            i++; // skip closing quote
                            // After a quoted field, we must have comma, newline, or end of input
                            if (i < n && input[i] !== ',' && input[i] !== '\n' && input[i] !== '\r') {
                                return null; // Invalid: quote not followed by delimiter
                            }
                            break;
                        }
                    } else if (input[i] === '\n' || input[i] === '\r') {
                        // Newline inside quoted field is literal
                        field += input[i];
                        i++;
                    } else {
                        field += input[i];
                        i++;
                    }
                }
                if (!isQuoted || i > n) {
                    // If we ran out of input without finding closing quote, it's invalid
                    // Actually the loop above breaks when i >= n, so we need to check if we properly closed
                    // Let me restructure this logic
                }
                
                // Check if we exited the while loop without finding a closing quote
                // This happens if i reached n without seeing an unmatched "
                // We need to track whether we found the closing quote
                let foundClosingQuote = false;
                // Re-parse for clarity - let me rewrite the parser more carefully
            }
            
            // Let me restart with a cleaner approach
            // Reset and use a different strategy
        }
        
        // I'll rewrite this function completely with a cleaner state machine
    }
    
    // Clean rewrite
    return parseCSVClean(input);
}

function parseCSVClean(input: string): ParsedCSV | null {
    const records: string[][] = [];
    let pos = 0;
    const len = input.length;
    
    while (pos <= len) {
        // Try to read a record
        if (pos >= len) {
            break;
        }
        
        const fields: string[] = [];
        let currentField: string | null = null;
        let inQuotes = false;
        let fieldStarted = false;
        let recordEnded = false;
        
        while (pos < len) {
            const ch = input[pos];
            
            if (!fieldStarted) {
                // Start of a new field
                fieldStarted = true;
                currentField = "";
                
                if (ch === '"') {
                    inQuotes = true;
                    pos++;
                    continue;
                }
            }
            
            if (inQuotes) {
                if (ch === '"') {
                    if (pos + 1 < len && input[pos + 1] === '"') {
                        // Escaped quote
                        currentField += '"';
                        pos += 2;
                    } else {
                        // Closing quote
                        inQuotes = false;
                        pos++;
                        // After closing quote, next char must be , \n \r or EOF
                        if (pos < len && input[pos] !== ',' && input[pos] !== '\n' && input[pos] !== '\r') {
                            return null;
                        }
                    }
                } else {
                    currentField += ch;
                    pos++;
                }
            } else {
                if (ch === ',') {
                    // End of field
                    fields.push(currentField!);
                    currentField = null;
                    fieldStarted = false;
                    inQuotes = false;
                    pos++;
                } else if (ch === '\r' || ch === '\n') {
                    // End of record
                    fields.push(currentField!);
                    currentField = null;
                    fieldStarted = false;
                    inQuotes = false;
                    
                    // Skip \r\n as a pair
                    if (ch === '\r' && pos + 1 < len && input[pos + 1] === '\n') {
                        pos += 2;
                    } else {
                        pos++;
                    }
                    recordEnded = true;
                    break;
                } else {
                    currentField += ch;
                    pos++;
                }
            }
        }
        
        // Handle end of input
        if (!recordEnded) {
            if (fieldStarted && currentField !== null) {
                fields.push(currentField);
            }
            // If we were in quotes at end of input, that's invalid
            if (inQuotes) {
                return null;
            }
        }
        
        // A record with zero fields means empty line - but per spec, 
        // "A record that is a single empty field (an empty line) is skipped."
        // An empty line would result in fields = [""] if there was content before \n
        // But actually if the line is truly empty (\n), then after parsing:
        // - fieldStarted becomes true on first char which is \n? No.
        // Let me trace: pos points to \n. !fieldStarted is true, so fieldStarted=true, currentField="".
        // Then ch=\n, inQuotes=false, so we go to else branch, ch is \n, push currentField ("") to fields.
        // So fields = [""]. This represents an empty line.
        
        // According to spec: "A record that is a single empty field (an empty line) is skipped."
        // So if fields.length === 1 && fields[0] === "", skip this record.
        if (fields.length === 1 && fields[0] === "") {
            // Skip empty line
            continue;
        }
        
        records.push(fields);
    }
    
    return { records };
}

function isValidInteger(s: string): boolean {
    if (s.length === 0) return false;
    let start = 0;
    if (s[0] === '-') {
        start = 1;
    }
    if (start >= s.length) return false; // Just "-" is invalid
    for (let i = start; i < s.length; i++) {
        if (s[i] < '0' || s[i] > '9') {
            return false;
        }
    }
    return true;
}

function main(): void {
    const stdin = fs.readFileSync(0, 'utf-8');
    
    // The first line is G V separated by space
    // Find the first newline
    let firstNewlineIdx = -1;
    for (let i = 0; i < stdin.length; i++) {
        if (stdin[i] === '\n') {
            firstNewlineIdx = i;
            break;
        }
        if (stdin[i] === '\r') {
            // Could be \r\n or just \r
            firstNewlineIdx = i;
            break;
        }
    }
    
    if (firstNewlineIdx === -1) {
        // No newline at all - entire input is just the G V line? Or empty?
        // If there's no CSV data, print nothing
        console.log("");
        process.exit(0);
    }
    
    const firstLine = stdin.substring(0, firstNewlineIdx).trim();
    const csvPart = stdin.substring(firstNewlineIdx);
    
    const parts = firstLine.split(/\s+/);
    if (parts.length !== 2) {
        console.log("ERR");
        process.exit(0);
    }
    
    const groupName = parts[0];
    const valueName = parts[1];
    
    // Parse CSV
    const parsed = parseCSVClean(csvPart);
    if (parsed === null) {
        console.log("ERR");
        process.exit(0);
    }
    
    const records = parsed.records;
    
    if (records.length === 0) {
        // No header even
        console.log("ERR");
        process.exit(0);
    }
    
    const header = records[0];
    
    // Check distinct names
    const nameSet = new Set<string>();
    for (const h of header) {
        if (nameSet.has(h)) {
            console.log("ERR");
            process.exit(0);
        }
        nameSet.add(h);
    }
    
    // Check that G and V are in header
    const groupIdx = header.indexOf(groupName);
    const valueIdx = header.indexOf(valueName);
    
    if (groupIdx === -1 || valueIdx === -1) {
        console.log("ERR");
        process.exit(0);
    }
    
    const numFields = header.length;
    const sums = new Map<string, number>();
    
    for (let r = 1; r < records.length; r++) {
        const row = records[r];
        
        // Must have same number of fields as header
        if (row.length !== numFields) {
            console.log("ERR");
            process.exit(0);
        }
        
        const groupVal = row[groupIdx];
        const valStr = row[valueIdx];
        
        if (!isValidInteger(valStr)) {
            console.log("ERR");
            process.exit(0);
        }
        
        const val = parseInt(valStr, 10);
        
        const currentSum = sums.get(groupVal) || 0;
        sums.set(groupVal, currentSum + val);
    }
    
    if (sums.size === 0) {
        // No data records
        process.exit(0);
    }
    
    // Sort by group value in ascending byte order
    const keys = Array.from(sums.keys());
    keys.sort((a, b) => {
        // Compare byte-wise using UTF-8 encoded bytes
        // In JS/TS, strings are UTF-16, but for ASCII and common cases, direct comparison works
        // For proper byte order, we should compare Buffer representations
        const bufA = Buffer.from(a, 'utf-8');
        const bufB = Buffer.from(b, 'utf-8');
        return bufA.compare(bufB);
    });
    
    for (const key of keys) {
        const sum = sums.get(key)!;
        console.log(`${key}\t${sum}`);
    }
    
    process.exit(0);
}

main();

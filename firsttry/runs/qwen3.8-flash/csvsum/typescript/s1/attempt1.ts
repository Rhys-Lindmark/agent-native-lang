import * as fs from 'fs';

interface ParseResult {
    valid: boolean;
    records?: string[][];
}

function parseCSV(text: string): ParseResult {
    const records: string[][] = [];
    let i = 0;
    const len = text.length;
    
    while (i < len) {
        // Start of a record
        const fields: string[] = [];
        
        while (true) {
            if (i >= len) {
                // End of input inside a field - this is invalid unless we just finished a record
                // But if we are here, it means we expected more content. 
                // Actually, if i>=len and we haven't hit newline/comma, the last field is incomplete?
                // No, end of input is a valid terminator for the last field.
                break;
            }
            
            const char = text[i];
            
            if (char === '"') {
                // Quoted field
                i++; // consume opening quote
                let fieldValue = '';
                let closed = false;
                
                while (i < len) {
                    const c = text[i];
                    if (c === '"') {
                        if (i + 1 < len && text[i + 1] === '"') {
                            fieldValue += '"';
                            i += 2;
                        } else {
                            // Closing quote
                            i++; // consume closing quote
                            closed = true;
                            break;
                        }
                    } else {
                        fieldValue += c;
                        i++;
                    }
                }
                
                if (!closed) {
                    return { valid: false };
                }
                
                // After closing quote, must be comma, newline, or EOF
                if (i < len) {
                    if (text[i] !== ',' && text[i] !== '\n') {
                        return { valid: false };
                    }
                }
                
                fields.push(fieldValue);
                
                if (i < len && text[i] === ',') {
                    i++; // consume comma
                    continue; // next field in same record
                } else if (i < len && text[i] === '\n') {
                    i++; // consume newline
                    break; // end of record
                } else {
                    // EOF
                    break; // end of record
                }
            } else {
                // Unquoted field
                let fieldValue = '';
                while (i < len) {
                    const c = text[i];
                    if (c === ',') {
                        i++; // consume comma
                        fields.push(fieldValue);
                        fieldValue = '';
                        break; // go to next field iteration via outer loop structure? 
                               // Wait, I need to handle the state properly.
                        // Let's restructure slightly for clarity.
                    } else if (c === '\n') {
                        i++; // consume newline
                        fields.push(fieldValue);
                        fieldValue = '';
                        // End of record
                        // We need to signal end of record
                        // This logic is getting messy with breaks/continues.
                        // Let's use a flag or separate loops.
                        break;
                    } else if (c === '"') {
                        // Quote in unquoted field
                        return { valid: false };
                    } else {
                        fieldValue += c;
                        i++;
                    }
                }
                
                // If we broke due to comma, we pushed field and need to continue to next field
                // If we broke due to newline, we pushed field and ended record
                // If we reached EOF, we push field and end record
                
                // Re-evaluating control flow...
                // The above inner loop mixes concerns. Let's rewrite cleanly.
            }
        }
    }
    
    // The previous implementation was flawed. Rewriting parseCSV entirely below.
    return { valid: false }; // Placeholder to avoid compile error in thought process, actual code follows
}

// Corrected CSV Parser
function parseCSVInput(text: string): ParseResult {
    const records: string[][] = [];
    let pos = 0;
    const len = text.length;

    while (pos < len) {
        const currentRecord: string[] = [];
        let atEndOfRecord = false;

        while (!atEndOfRecord) {
            if (pos >= len) {
                // End of input reached unexpectedly in middle of parsing a field?
                // If we are here, it means we were expecting a field but got nothing.
                // However, if the previous character was a comma, we expect one more field.
                // If the previous character was a newline, we shouldn't be here.
                // This state implies an empty field at EOF? Or malformed.
                // Let's look at how we advance pos.
                break;
            }

            const char = text[pos];

            if (char === '"') {
                // Quoted field
                pos++; // skip opening "
                let value = "";
                let foundClosingQuote = false;

                while (pos < len) {
                    const c = text[pos];
                    if (c === '"') {
                        if (pos + 1 < len && text[pos + 1] === '"') {
                            value += '"';
                            pos += 2;
                        } else {
                            // Closing quote
                            foundClosingQuote = true;
                            pos++; // skip closing "
                            break;
                        }
                    } else {
                        value += c;
                        pos++;
                    }
                }

                if (!foundClosingQuote) {
                    return { valid: false };
                }

                currentRecord.push(value);

                // Check what follows the closing quote
                if (pos < len) {
                    const nextChar = text[pos];
                    if (nextChar === ',') {
                        pos++; // consume comma, continue to next field
                    } else if (nextChar === '\n') {
                        pos++; // consume newline, end of record
                        atEndOfRecord = true;
                    } else {
                        // Invalid: quote followed by something other than comma/newline/EOF
                        return { valid: false };
                    }
                } else {
                    // EOF after quoted field
                    atEndOfRecord = true;
                }
            } else {
                // Unquoted field
                let value = "";
                let terminatedByComma = false;
                let terminatedByNewline = false;

                while (pos < len) {
                    const c = text[pos];
                    if (c === ',') {
                        terminatedByComma = true;
                        pos++; // consume comma
                        break;
                    } else if (c === '\n') {
                        terminatedByNewline = true;
                        pos++; // consume newline
                        break;
                    } else if (c === '"') {
                        // Quote in unquoted field
                        return { valid: false };
                    } else {
                        value += c;
                        pos++;
                    }
                }

                currentRecord.push(value);

                if (terminatedByNewline) {
                    atEndOfRecord = true;
                } else if (terminatedByComma) {
                    // Continue loop to parse next field
                } else {
                    // Reached EOF without comma or newline
                    atEndOfRecord = true;
                }
            }
        }

        // Check if this record is just a single empty field (empty line)
        // An empty line results in currentRecord being [""] because we parsed an empty unquoted field before hitting \n
        if (currentRecord.length === 1 && currentRecord[0] === "") {
            // Skip empty records
            continue;
        }

        records.push(currentRecord);
    }

    return { valid: true, records };
}

function main(): void {
    try {
        const stdinData = fs.readFileSync(0, 'utf8');
        
        if (stdinData.trim() === '') {
             // Handle completely empty input? 
             // Task says first line is G V. If empty, likely ERR or nothing?
             // "Print nothing if there are no data records."
             // But if header is missing/invalid, it's ERR.
             // Let's rely on parser and validation.
             console.log('ERR');
             process.exit(0);
        }

        const result = parseCSVInput(stdinData);
        
        if (!result.valid || !result.records) {
            console.log('ERR');
            process.exit(0);
        }

        const records = result.records;
        
        if (records.length === 0) {
            // No header even?
            console.log('ERR');
            process.exit(0);
        }

        const header = records[0];
        
        // Validate header names distinct
        const uniqueHeaders = new Set(header);
        if (uniqueHeaders.size !== header.length) {
            console.log('ERR');
            process.exit(0);
        }

        // Find indices of G and V columns from first line of input
        // The first line of input is "G V", not part of CSV records parsed above?
        // Wait. The task says:
        // "Input: the first line is `G V` ... The rest of stdin is CSV text"
        // My parser read ALL of stdin as CSV.
        // I need to separate the first line from the rest.
        
        // Re-reading task:
        // "Input: the first line is `G V`: the names of the group column and the value column, separated by one space."
        // "The rest of stdin is CSV text:"
        // So the CSV text starts AFTER the first line.
        
        // I should split the input into the first line and the rest.
        
        // Let's restart the main logic with correct input splitting.
        
        // Note: The example shows:
        // city amount
        // city,amount
        // Paris,3
        // ...
        // So "city amount" is NOT a CSV record. It specifies which columns to use.
        // The CSV itself has headers "city,amount".
        
        // Correction:
        // 1. Read all stdin.
        // 2. Split into lines? No, CSV can have newlines in quotes.
        // 3. But the FIRST LINE is special. It contains G and V names.
        // 4. Does the first line contain newlines in quotes? Unlikely given format "G V".
        // 5. Assume first line ends at first \n.
        
        const firstNewlineIndex = stdinData.indexOf('\n');
        let configLine: string;
        let csvContent: string;
        
        if (firstNewlineIndex === -1) {
            configLine = stdinData;
            csvContent = "";
        } else {
            configLine = stdinData.substring(0, firstNewlineIndex);
            csvContent = stdinData.substring(firstNewlineIndex + 1);
        }
        
        // Parse config line
        const parts = configLine.split(' ');
        if (parts.length !== 2) {
            console.log('ERR');
            process.exit(0);
        }
        
        const gName = parts[0];
        const vName = parts[1];
        
        // Now parse the CSV content
        const csvResult = parseCSVInput(csvContent);
        
        if (!csvResult.valid || !csvResult.records) {
            console.log('ERR');
            process.exit(0);
        }
        
        const csvRecords = csvResult.records;
        
        if (csvRecords.length === 0) {
            // No header row in CSV
            console.log('ERR');
            process.exit(0);
        }
        
        const csvHeader = csvRecords[0];
        
        // Check distinct headers
        if (new Set(csvHeader).size !== csvHeader.length) {
            console.log('ERR');
            process.exit(0);
        }
        
        // Find indices
        const gIndex = csvHeader.indexOf(gName);
        const vIndex = csvHeader.indexOf(vName);
        
        if (gIndex === -1 || vIndex === -1) {
            console.log('ERR');
            process.exit(0);
        }
        
        const sums = new Map<string, number>();
        
        // Process data records
        for (let i = 1; i < csvRecords.length; i++) {
            const record = csvRecords[i];
            
            // Check field count
            if (record.length !== csvHeader.length) {
                console.log('ERR');
                process.exit(0);
            }
            
            const groupVal = record[gIndex];
            const valStr = record[vIndex];
            
            // Validate integer
            if (!/^-?\d+$/.test(valStr)) {
                console.log('ERR');
                process.exit(0);
            }
            
            const numVal = parseInt(valStr, 10);
            
            const currentSum = sums.get(groupVal) || 0;
            sums.set(groupVal, currentSum + numVal);
        }
        
        // Output
        if (sums.size === 0) {
            // No data records processed (e.g., only header)
            // Task: "Print nothing if there are no data records."
            // Note: If there are groups with sum 0, they still print.
            // But if map is empty, it means no valid data rows added any keys.
            process.exit(0);
        }
        
        const sortedKeys = Array.from(sums.keys()).sort();
        
        for (const key of sortedKeys) {
            const sum = sums.get(key)!;
            console.log(`${key}\t${sum}`);
        }
        
    } catch (e) {
        console.log('ERR');
    }
    
    process.exit(0);
}

main();

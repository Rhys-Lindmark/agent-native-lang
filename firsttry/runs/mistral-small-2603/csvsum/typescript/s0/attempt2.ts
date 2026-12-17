// @ts-check
import { readFileSync } from 'node:fs';

function main() {
    try {
        const input = readFileSync(0, 'utf-8');
        const result = processInput(input);
        if (result === null) {
            process.stdout.write('ERR\n');
        } else {
            process.stdout.write(result);
        }
    } catch {
        process.stdout.write('ERR\n');
    }
    process.exit(0);
}

function processInput(input: string): string | null {
    const lines = input.split('\n');

    // Skip the first line (G V description) and find the header
    let headerLine: string | null = null;
    let i = 1; // Skip first line
    for (; i < lines.length; i++) {
        if (lines[i].trim() !== '') {
            headerLine = lines[i];
            break;
        }
    }

    if (headerLine === null) {
        return null; // No header found
    }

    // Parse header
    const headerMatch = headerLine.match(/^([^,\s]+)\s+([^,\s]+)$/);
    if (!headerMatch) {
        return null;
    }
    const [, groupCol, valueCol] = headerMatch;

    // Find all headers and their positions
    const headers = parseCsvLine(headerLine);
    if (headers.length === 0) {
        return null;
    }

    // Find positions of group and value columns
    const groupColIndex = headers.findIndex(h => h === groupCol);
    const valueColIndex = headers.findIndex(h => h === valueCol);
    if (groupColIndex === -1 || valueColIndex === -1) {
        return null;
    }

    // Process data records
    const sums: Record<string, number> = {};

    for (; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line === '') {
            continue; // Skip empty lines
        }

        const fields = parseCsvLine(line);
        if (fields.length !== headers.length) {
            return null;
        }

        const valueStr = fields[valueColIndex];
        const valueMatch = valueStr.match(/^-?\d+$/);
        if (!valueMatch) {
            return null;
        }

        const value = parseInt(valueStr, 10);
        const group = fields[groupColIndex];

        sums[group] = (sums[group] || 0) + value;
    }

    // Generate output
    const outputLines = Object.entries(sums)
        .sort(([a], [b]) => a.localeCompare(b))
        .map(([group, sum]) => `${group}\t${sum}`);

    return outputLines.join('\n') + (outputLines.length > 0 ? '\n' : '');
}

function parseCsvLine(line: string): string[] {
    const fields: string[] = [];
    let currentField = '';
    let inQuotes = false;
    let i = 0;

    while (i < line.length) {
        const char = line[i];

        if (inQuotes) {
            if (char === '"') {
                // Check for escaped quote
                if (i + 1 < line.length && line[i + 1] === '"') {
                    currentField += '"';
                    i += 2;
                    continue;
                }
                // End of quoted field
                inQuotes = false;
                i++;
                // After a quote, there must be comma, end, or space (but we'll be lenient)
                while (i < line.length && line[i] === ' ') i++;
                if (i < line.length && line[i] !== ',') {
                    return []; // Invalid format
                }
                continue;
            }
            currentField += char;
            i++;
        } else {
            if (char === '"') {
                // Start of quoted field
                inQuotes = true;
                i++;
                continue;
            }
            if (char === ',') {
                fields.push(currentField);
                currentField = '';
                i++;
                continue;
            }
            currentField += char;
            i++;
        }
    }

    if (inQuotes) {
        return []; // Unclosed quote
    }

    fields.push(currentField);
    return fields;
}

main();

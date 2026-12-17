import * as fs from 'fs';

function tokenizeLine(line: string): string {
    const len = line.length;
    let i = 0;
    const tokens: string[] = [];

    while (i < len) {
        // Skip spaces and tabs
        if (line[i] === ' ' || line[i] === '\t') {
            i++;
            continue;
        }

        const startCol = i + 1; // 1-based column
        const ch = line[i];

        // ID: ASCII letter or _, then letters, digits, _
        if ((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z') || ch === '_') {
            let j = i + 1;
            while (j < len) {
                const c = line[j];
                if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c === '_') {
                    j++;
                } else {
                    break;
                }
            }
            const text = line.substring(i, j);
            tokens.push(`ID:${text}`);
            i = j;
            continue;
        }

        // INT: one or more digits. If immediately followed by letter or _, error at first digit's column.
        if (ch >= '0' && ch <= '9') {
            let j = i + 1;
            while (j < len && line[j] >= '0' && line[j] <= '9') {
                j++;
            }
            // Check if the character after the digits is a letter or underscore
            if (j < len) {
                const nextCh = line[j];
                if ((nextCh >= 'A' && nextCh <= 'Z') || (nextCh >= 'a' && nextCh <= 'z') || nextCh === '_') {
                    return `ERR ${startCol}`;
                }
            }
            const text = line.substring(i, j);
            tokens.push(`INT:${text}`);
            i = j;
            continue;
        }

        // STR: " ... " with escapes
        if (ch === '"') {
            let j = i + 1;
            let closed = false;
            while (j < len) {
                const c = line[j];
                if (c === '\\') {
                    // Backslash escape
                    if (j + 1 >= len) {
                        // Backslash at end of line without following char -> missing closing quote? 
                        // Actually, backslash must be followed by one of ", \, n, t.
                        // If there's no next char, it's an error at the backslash's column.
                        return `ERR ${j + 1}`;
                    }
                    const escChar = line[j + 1];
                    if (escChar === '"' || escChar === '\\' || escChar === 'n' || escChar === 't') {
                        j += 2;
                    } else {
                        // Invalid escape: error at backslash's column
                        return `ERR ${j + 1}`;
                    }
                } else if (c === '"') {
                    closed = true;
                    j++;
                    break;
                } else {
                    j++;
                }
            }
            if (!closed) {
                // Missing closing quote: error at opening quote's column
                return `ERR ${startCol}`;
            }
            const text = line.substring(i, j);
            tokens.push(`STR:${text}`);
            i = j;
            continue;
        }

        // OP: longest match among == != <= >= && || and single chars + - * / < > = ! ( ) { } ;
        const twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
        const singleCharOps = ['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';'];

        let matchedOp = false;
        if (i + 1 < len) {
            const twoChar = line.substring(i, i + 2);
            if (twoCharOps.includes(twoChar)) {
                tokens.push(`OP:${twoChar}`);
                i += 2;
                matchedOp = true;
            }
        }

        if (!matchedOp) {
            if (singleCharOps.includes(ch)) {
                tokens.push(`OP:${ch}`);
                i++;
                matchedOp = true;
            }
        }

        if (matchedOp) {
            continue;
        }

        // Any other character is an error at its column
        return `ERR ${startCol}`;
    }

    return tokens.join(' ');
}

function main(): void {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (const line of lines) {
        // Skip empty lines or lines with only spaces and tabs
        if (/^[ \t]*$/.test(line)) {
            continue;
        }
        const result = tokenizeLine(line);
        process.stdout.write(result + '\n');
    }
}

main();

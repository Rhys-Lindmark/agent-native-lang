const fs = require('fs');

/**
 * Tokenizes a single line of text according to the specified rules.
 * Returns a string of tokens or an ERR string.
 */
function tokenizeLine(line) {
    if (line.trim() === '' && !line.includes('\n')) return null; 
    // Note: The prompt says skip lines that are empty or contain only spaces/tabs.
    // We handle this by checking if the trimmed line is empty.
    if (/^[ \t]*$/.test(line)) return null;

    let pos = 0;
    const tokens = [];
    const len = line.length;

    while (pos < len) {
        const char = line[pos];

        // Skip spaces and tabs
        if (char === ' ' || char === '\t') {
            pos++;
            continue;
        }

        const col = pos + 1;

        // ID: [A-Za-z_][A-Za-z0-9_]*
        if (/[A-Za-z_]/.test(char)) {
            let start = pos;
            while (pos < len && /[A-Za-z0-9_]/.test(line[pos])) {
                pos++;
            }
            tokens.push(`ID:${line.substring(start, pos)}`);
            continue;
        }

        // INT: [0-9]+ (Error if followed by letter/underscore)
        if (/[0-9]/.test(char)) {
            let start = pos;
            while (pos < len && /[0-9]/.test(line[pos])) {
                pos++;
            }
            if (pos < len && /[A-Za-z_]/.test(line[pos])) {
                return `ERR ${col}`;
            }
            tokens.push(`INT:${line.substring(start, pos)}`);
            continue;
        }

        // STR: " ... "
        if (char === '"') {
            let start = pos;
            let content = '"';
            pos++;
            let closed = false;
            while (pos < len) {
                if (line[pos] === '\\') {
                    if (pos + 1 >= len) {
                        return `ERR ${pos + 1}`; // Backslash at end of line
                    }
                    const next = line[pos + 1];
                    if (['"', '\\', 'n', 't'].includes(next)) {
                        content += '\\' + next;
                        pos += 2;
                    } else {
                        return `ERR ${pos + 1}`;
                    }
                } else if (line[pos] === '"') {
                    content += '"';
                    pos++;
                    closed = true;
                    break;
                } else {
                    content += line[pos];
                    pos++;
                }
            }
            if (!closed) return `ERR ${col}`;
            tokens.push(`STR:${content}`);
            continue;
        }

        // OP: Longest match
        const twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
        let foundOp = false;
        
        // Check 2-char operators
        if (pos + 1 < len) {
            const pair = line.substring(pos, pos + 2);
            if (twoCharOps.includes(pair)) {
                tokens.push(`OP:${pair}`);
                pos += 2;
                foundOp = true;
            }
        }

        if (!foundOp) {
            const oneCharOps = '+-*/<>=!(){};';
            if (oneCharOps.includes(char)) {
                tokens.push(`OP:${char}`);
                pos++;
                foundOp = true;
            }
        }

        if (foundOp) continue;

        // Any other character is an error
        return `ERR ${col}`;
    }

    return tokens.join(' ');
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    // Handle the case where the last newline creates an extra empty element
    if (lines.length > 0 && lines[lines.length - 1] === '') {
        lines.pop();
    }

    for (const line of lines) {
        const result = tokenizeLine(line);
        if (result !== null) {
            process.stdout.write(result + '\n');
        }
    }
}

main();

const fs = require('fs');

/**
 * Tokenizes a single line of input according to the specified grammar.
 * Returns a string of tokens "KIND:text ..." or "ERR column".
 */
function tokenizeLine(line) {
    // Skip lines that are empty or contain only spaces and tabs
    if (/^[ \t]*$/.test(line)) return null;

    let pos = 0;
    const tokens = [];
    const lineLen = line.length;

    while (pos < lineLen) {
        // Skip spaces and tabs
        if (line[pos] === ' ' || line[pos] === '\t') {
            pos++;
            continue;
        }

        const col = pos + 1;
        const char = line[pos];

        // ID: [A-Za-z_][A-Za-z0-9_]*
        if (/[A-Za-z_]/.test(char)) {
            let start = pos;
            while (pos < lineLen && /[A-Za-z0-9_]/.test(line[pos])) {
                pos++;
            }
            tokens.push(`ID:${line.substring(start, pos)}`);
        } 
        // INT: [0-9]+ (Error if followed by [A-Za-z_])
        else if (/[0-9]/.test(char)) {
            let start = pos;
            while (pos < lineLen && /[0-9]/.test(line[pos])) {
                pos++;
            }
            if (pos < lineLen && /[A-Za-z_]/.test(line[pos])) {
                return `ERR ${col}`;
            }
            tokens.push(`INT:${line.substring(start, pos)}`);
        } 
        // STR: " ... "
        else if (char === '"') {
            let start = pos;
            let content = '"';
            pos++; // consume opening quote
            let closed = false;

            while (pos < lineLen) {
                if (line[pos] === '\\') {
                    if (pos + 1 >= lineLen) break; // Error: missing closing quote
                    const next = line[pos + 1];
                    if (['"', '\\', 'n', 't'].includes(next)) {
                        content += line[pos] + next;
                        pos += 2;
                    } else {
                        // Error at the backslash's column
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
        } 
        // OP: Multi-char then single-char
        else {
            const twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
            const singleCharOps = ['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';'];
            
            let matched = false;
            const pair = line.substring(pos, pos + 2);
            
            if (twoCharOps.includes(pair)) {
                tokens.push(`OP:${pair}`);
                pos += 2;
                matched = true;
            } else if (singleCharOps.includes(char)) {
                tokens.push(`OP:${char}`);
                pos += 1;
                matched = true;
            }

            if (!matched) {
                return `ERR ${col}`;
            }
        }
    }

    return tokens.join(' ');
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    // We process all lines but the last one might be an empty string 
    // if the file ends with a newline.
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        // Only process if it's not the very last empty line caused by split
        if (i === lines.length - 1 && line === '' && input.endsWith('\n')) {
            continue;
        }
        
        const result = tokenizeLine(line);
        if (result !== null) {
            process.stdout.write(result + '\n');
        }
    }
}

main();

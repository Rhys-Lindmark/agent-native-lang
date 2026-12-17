import * as readline from 'readline';

interface Token {
    kind: string;
    text: string;
}

function tokenizeLine(line: string): string {
    if (line.trim().length === 0) {
        return '';
    }

    const tokens: Token[] = [];
    let i = 0;
    const n = line.length;

    while (i < n) {
        // Skip spaces and tabs
        if (line[i] === ' ' || line[i] === '\t') {
            i++;
            continue;
        }

        const ch = line[i];

        // ID: starts with letter or underscore
        if ((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z') || ch === '_') {
            const start = i;
            i++;
            while (i < n) {
                const c = line[i];
                if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c === '_') {
                    i++;
                } else {
                    break;
                }
            }
            tokens.push({ kind: 'ID', text: line.substring(start, i) });
            continue;
        }

        // INT: one or more digits
        if (ch >= '0' && ch <= '9') {
            const start = i;
            i++;
            while (i < n && line[i] >= '0' && line[i] <= '9') {
                i++;
            }
            // Check if immediately followed by letter or underscore -> error at first digit's column
            if (i < n) {
                const nextCh = line[i];
                if ((nextCh >= 'A' && nextCh <= 'Z') || (nextCh >= 'a' && nextCh <= 'z') || nextCh === '_') {
                    return `ERR ${start + 1}`;
                }
            }
            tokens.push({ kind: 'INT', text: line.substring(start, i) });
            continue;
        }

        // STR: starts with double quote
        if (ch === '"') {
            const start = i;
            i++; // skip opening quote
            let closed = false;
            while (i < n) {
                const c = line[i];
                if (c === '\\') {
                    // Backslash must be followed by ", \, n, or t
                    if (i + 1 >= n) {
                        // No character after backslash -> error at backslash's column
                        return `ERR ${i + 1}`;
                    }
                    const nextC = line[i + 1];
                    if (nextC !== '"' && nextC !== '\\' && nextC !== 'n' && nextC !== 't') {
                        return `ERR ${i + 1}`;
                    }
                    i += 2; // consume backslash and escaped char
                } else if (c === '"') {
                    i++; // consume closing quote
                    closed = true;
                    break;
                } else {
                    i++;
                }
            }
            if (!closed) {
                return `ERR ${start + 1}`;
            }
            tokens.push({ kind: 'STR', text: line.substring(start, i) });
            continue;
        }

        // OP: longest match among two-char ops, then single-char ops
        // Two-character operators: == != <= >= && ||
        if (i + 1 < n) {
            const twoChar = line.substring(i, i + 2);
            if (twoChar === '==' || twoChar === '!=' || twoChar === '<=' || twoChar === '>=' || twoChar === '&&' || twoChar === '||') {
                tokens.push({ kind: 'OP', text: twoChar });
                i += 2;
                continue;
            }
        }

        // Single-character operators: + - * / < > = ! ( ) { } ;
        const singleOps = new Set(['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';']);
        if (singleOps.has(ch)) {
            tokens.push({ kind: 'OP', text: ch });
            i++;
            continue;
        }

        // Any other character is an error at its column
        return `ERR ${i + 1}`;
    }

    return tokens.map(t => `${t.kind}:${t.text}`).join(' ');
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line: string) => {
    const result = tokenizeLine(line);
    console.log(result);
});

rl.on('close', () => {
    process.exit(0);
});

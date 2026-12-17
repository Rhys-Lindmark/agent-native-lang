const fs = require('fs');

function tokenizeLine(line) {
    const len = line.length;
    let pos = 0;
    const tokens = [];

    while (pos < len) {
        // Skip spaces and tabs
        if (line[pos] === ' ' || line[pos] === '\t') {
            pos++;
            continue;
        }

        const ch = line[pos];
        const col = pos + 1; // 1-based column

        // ID: starts with letter or _
        if ((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z') || ch === '_') {
            let start = pos;
            pos++;
            while (pos < len) {
                const c = line[pos];
                if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c === '_') {
                    pos++;
                } else {
                    break;
                }
            }
            tokens.push({ kind: 'ID', text: line.slice(start, pos) });
            continue;
        }

        // INT: one or more digits
        if (ch >= '0' && ch <= '9') {
            let start = pos;
            pos++;
            while (pos < len && line[pos] >= '0' && line[pos] <= '9') {
                pos++;
            }
            // Check if immediately followed by a letter or _
            if (pos < len) {
                const nextCh = line[pos];
                if ((nextCh >= 'A' && nextCh <= 'Z') || (nextCh >= 'a' && nextCh <= 'z') || nextCh === '_') {
                    return { error: true, col: start + 1 };
                }
            }
            tokens.push({ kind: 'INT', text: line.slice(start, pos) });
            continue;
        }

        // STR: starts with "
        if (ch === '"') {
            let start = pos;
            pos++; // skip opening quote
            let closed = false;
            while (pos < len) {
                const c = line[pos];
                if (c === '\\') {
                    // Backslash escape
                    pos++;
                    if (pos >= len) {
                        // End of line after backslash - this is an error at the backslash's column
                        return { error: true, col: pos }; // pos is now past the backslash, so the backslash was at pos-1, which is 1-based pos
                    }
                    const escCh = line[pos];
                    if (escCh === '"' || escCh === '\\' || escCh === 'n' || escCh === 't') {
                        pos++;
                    } else {
                        // Invalid escape character
                        return { error: true, col: pos }; // The backslash is at pos-1 (0-based), so column is pos
                    }
                } else if (c === '"') {
                    pos++; // skip closing quote
                    closed = true;
                    break;
                } else {
                    pos++;
                }
            }
            if (!closed) {
                // Missing closing quote
                return { error: true, col: start + 1 };
            }
            tokens.push({ kind: 'STR', text: line.slice(start, pos) });
            continue;
        }

        // OP: longest match
        // Two-character operators first
        if (pos + 1 < len) {
            const twoChar = line[pos] + line[pos + 1];
            if (twoChar === '==' || twoChar === '!=' || twoChar === '<=' || twoChar === '>=' || twoChar === '&&' || twoChar === '||') {
                tokens.push({ kind: 'OP', text: twoChar });
                pos += 2;
                continue;
            }
        }

        // Single-character operators
        if ('+-*/<>=!(){};'.includes(ch)) {
            tokens.push({ kind: 'OP', text: ch });
            pos++;
            continue;
        }

        // Any other character is an error
        return { error: true, col: col };
    }

    return { tokens };
}

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split(/\r?\n/);
    const outputLines = [];

    for (const line of lines) {
        // Skip empty lines or lines with only spaces and tabs
        if (line.trim().length === 0 && /^[ \t]*$/.test(line)) {
            continue;
        }
        // Actually, the problem says "skip lines that are empty or contain only spaces and tabs"
        // So we check if the line consists only of spaces and tabs (or is empty)
        if (/^[ \t]*$/.test(line)) {
            continue;
        }

        const result = tokenizeLine(line);
        if (result.error) {
            outputLines.push(`ERR ${result.col}`);
        } else {
            const tokenStrs = result.tokens.map(t => `${t.kind}:${t.text}`);
            outputLines.push(tokenStrs.join(' '));
        }
    }

    process.stdout.write(outputLines.join('\n') + (outputLines.length > 0 ? '\n' : ''));
    process.exit(0);
}

main();

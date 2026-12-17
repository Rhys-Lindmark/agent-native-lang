const readline = require('readline');

function tokenizeLine(line) {
    const tokens = [];
    let i = 0;
    const n = line.length;

    while (i < n) {
        // Skip whitespace
        if (line[i] === ' ' || line[i] === '\t') {
            i++;
            continue;
        }

        // Check for ID: letter or _ followed by letters, digits, or _
        if (/[A-Za-z_]/.test(line[i])) {
            let start = i;
            i++;
            while (i < n && /[A-Za-z0-9_]/.test(line[i])) {
                i++;
            }
            tokens.push({ kind: 'ID', text: line.substring(start, i), col: start + 1 });
            continue;
        }

        // Check for INT: one or more digits
        if (/\d/.test(line[i])) {
            let start = i;
            i++;
            while (i < n && /\d/.test(line[i])) {
                i++;
            }
            // Check if followed by letter or _
            if (i < n && /[A-Za-z_]/.test(line[i])) {
                return { error: true, col: start + 1 };
            }
            tokens.push({ kind: 'INT', text: line.substring(start, i), col: start + 1 });
            continue;
        }

        // Check for STR: starts with "
        if (line[i] === '"') {
            let start = i;
            i++;
            let strText = '"';
            while (i < n) {
                if (line[i] === '"') {
                    strText += '"';
                    i++;
                    break;
                } else if (line[i] === '\\') {
                    if (i + 1 >= n) {
                        return { error: true, col: start + 1 };
                    }
                    const next = line[i + 1];
                    if (next !== '"' && next !== '\\' && next !== 'n' && next !== 't') {
                        return { error: true, col: i + 1 };
                    }
                    strText += '\\' + next;
                    i += 2;
                } else {
                    strText += line[i];
                    i++;
                }
            }
            if (strText[0] !== '"' || strText[strText.length - 1] !== '"') {
                return { error: true, col: start + 1 };
            }
            tokens.push({ kind: 'STR', text: strText, col: start + 1 });
            continue;
        }

        // Check for OP: longest match first
        const ops = ['==', '!=', '<=', '>=', '&&', '||', '+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';'];
        let matched = false;
        for (const op of ops) {
            if (line.startsWith(op, i)) {
                tokens.push({ kind: 'OP', text: op, col: i + 1 });
                i += op.length;
                matched = true;
                break;
            }
        }
        if (matched) {
            continue;
        }

        // Any other character is an error
        return { error: true, col: i + 1 };
    }

    return { tokens };
}

function processLine(line) {
    if (line.trim().length === 0) {
        return null;
    }
    const result = tokenizeLine(line);
    if (result.error) {
        return `ERR ${result.col}`;
    }
    return result.tokens.map(t => `${t.kind}:${t.text}`).join(' ');
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    const output = processLine(line);
    if (output !== null) {
        console.log(output);
    }
});

rl.on('close', () => {
    process.exit(0);
});

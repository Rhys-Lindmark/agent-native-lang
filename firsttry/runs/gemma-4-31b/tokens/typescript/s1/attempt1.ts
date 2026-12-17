import * as readline from 'node:readline';

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

function tokenizeLine(line: string): string {
    if (!line || line.trim() === '') return '';

    const tokens: string[] = [];
    let cursor = 0;

    while (cursor < line.length) {
        // Skip spaces and tabs
        if (line[cursor] === ' ' || line[cursor] === '\t') {
            cursor++;
            continue;
        }

        const char = line[cursor];
        const col = cursor + 1;

        // ID: [A-Za-z_][A-Za-z0-9_]*
        if (/[a-zA-Z_]/.test(char)) {
            let start = cursor;
            while (cursor < line.length && /[a-zA-Z0-9_]/.test(line[cursor])) {
                cursor++;
            }
            tokens.push(`ID:${line.substring(start, cursor)}`);
        } 
        // INT: [0-9]+ (Error if followed by ID char)
        else if (/[0-9]/.test(char)) {
            let start = cursor;
            while (cursor < line.length && /[0-9]/.test(line[cursor])) {
                cursor++;
            }
            if (cursor < line.length && /[a-zA-Z_]/.test(line[cursor])) {
                return `ERR ${col}`;
            }
            tokens.push(`INT:${line.substring(start, cursor)}`);
        } 
        // STR: " ... "
        else if (char === '"') {
            let start = cursor;
            cursor++; // skip opening quote
            let content = '"';
            while (cursor < line.length) {
                if (line[cursor] === '\\') {
                    const next = line[cursor + 1];
                    if (next === '"' || next === '\\' || next === 'n' || next === 't') {
                        content += line[cursor] + next;
                        cursor += 2;
                    } else {
                        return `ERR ${cursor + 1}`;
                    }
                } else if (line[cursor] === '"') {
                    content += '"';
                    cursor++;
                    break;
                } else {
                    content += line[cursor];
                    cursor++;
                }
            }
            if (cursor >= line.length && (content.length === 1 || content[content.length-1] !== '"')) {
                return `ERR ${col}`;
            }
            tokens.push(`STR:${content}`);
        } 
        // OP: Longest match
        else {
            const twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
            const oneCharOps = ['+', '-', '*', '/', '<', '>', '=', '!', '(', ')', '{', '}', ';'];
            
            const slice2 = line.substring(cursor, cursor + 2);
            if (twoCharOps.includes(slice2)) {
                tokens.push(`OP:${slice2}`);
                cursor += 2;
            } else if (oneCharOps.includes(char)) {
                tokens.push(`OP:${char}`);
                cursor++;
            } else {
                return `ERR ${col}`;
            }
        }
    }

    return tokens.join(' ');
}

rl.on('line', (line) => {
    const result = tokenizeLine(line);
    if (result) {
        process.stdout.write(result + '\n');
    }
});

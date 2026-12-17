import * as readline from 'node:readline';

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

async function run() {
    for await (const line of rl) {
        if (!line || line.trim() === "") continue;
        process.stdout.write(tokenizeLine(line) + "\n");
    }
}

function tokenizeLine(line: string): string {
    const tokens: string[] = [];
    let i = 0;

    while (i < line.length) {
        const char = line[i];

        // Skip spaces and tabs
        if (char === ' ' || char === '\t') {
            i++;
            continue;
        }

        // ID
        if (/[a-zA-Z_]/.test(char)) {
            let start = i;
            while (i < line.length && /[a-zA-Z0-9_]/.test(line[i])) {
                i++;
            }
            tokens.push(`ID:${line.substring(start, i)}`);
            continue;
        }

        // INT
        if (/[0-9]/.test(char)) {
            let start = i;
            while (i < line.length && /[0-9]/.test(line[i])) {
                i++;
            }
            if (i < line.length && /[a-zA-Z_]/.test(line[i])) {
                return `ERR ${start + 1}`;
            }
            tokens.push(`INT:${line.substring(start, i)}`);
            continue;
        }

        // STR
        if (char === '"') {
            let start = i;
            let content = '"';
            i++;
            let closed = false;
            while (i < line.length) {
                if (line[i] === '"') {
                    content += '"';
                    i++;
                    closed = true;
                    break;
                } else if (line[i] === '\\') {
                    const next = line[i + 1];
                    if (next === '"' || next === '\\' || next === 'n' || next === 't') {
                        content += line[i] + next;
                        i += 2;
                    } else {
                        return `ERR ${i + 1}`;
                    }
                } else {
                    content += line[i];
                    i++;
                }
            }
            if (!closed) return `ERR ${start + 1}`;
            tokens.push(`STR:${content}`);
            continue;
        }

        // OP
        const twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
        const twoCharMatch = line.substring(i, i + 2);
        if (twoCharOps.includes(twoCharMatch)) {
            tokens.push(`OP:${twoCharMatch}`);
            i += 2;
            continue;
        }

        const singleOps = "+-*/<>=!(){};";
        if (singleOps.includes(char)) {
            tokens.push(`OP:${char}`);
            i++;
            continue;
        }

        // Error
        return `ERR ${i + 1}`;
    }

    return tokens.join(' ');
}

run().catch(() => process.exit(0));

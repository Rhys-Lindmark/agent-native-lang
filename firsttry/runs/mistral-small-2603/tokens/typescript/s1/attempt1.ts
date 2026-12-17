/// <reference types="node" />

type Token = { kind: string; text: string; col: number };
type Result = Token[] | { err: number };

function tokenizeLine(line: string, lineNum: number): Result {
    const tokens: Token[] = [];
    let pos = 0;
    const len = line.length;

    function err(col: number): Result {
        return { err: col };
    }

    function skipWhitespace(): void {
        while (pos < len && (line[pos] === ' ' || line[pos] === '\t')) {
            pos++;
        }
    }

    function match1(ch: string): boolean {
        return pos < len && line[pos] === ch;
    }

    function take1(): string {
        return line[pos++];
    }

    function takeWhile(pred: (ch: string) => boolean): string {
        let start = pos;
        while (pos < len && pred(line[pos])) {
            pos++;
        }
        return line.slice(start, pos);
    }

    function readId(): Token | null {
        const col = pos + 1;
        if (pos >= len) return null;
        const ch = line[pos];
        if (!(ch === '_' || (ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z'))) {
            return null;
        }
        take1();
        takeWhile(ch => ch === '_' || ch >= '0' && ch <= '9' || ch >= 'A' && ch <= 'Z' || ch >= 'a' && ch <= 'z');
        return { kind: 'ID', text: line.slice(col - 1, pos), col };
    }

    function readInt(): Token | null {
        const col = pos + 1;
        if (pos >= len || !/[0-9]/.test(line[pos])) return null;
        takeWhile(ch => /[0-9]/.test(ch));
        const numText = line.slice(col - 1, pos);
        if (pos < len) {
            const next = line[pos];
            if (next === '_' || (next >= 'A' && next <= 'Z') || (next >= 'a' && next <= 'z')) {
                return { kind: 'ERR', text: numText + next, col };
            }
        }
        return { kind: 'INT', text: numText, col };
    }

    function readStr(): Token | null {
        const col = pos + 1;
        if (!match1('"')) return null;
        take1();
        let text = '"';
        let content = '';
        while (pos < len) {
            const ch = take1();
            if (ch === '"') {
                text += content + '"';
                return { kind: 'STR', text, col };
            }
            if (ch === '\\') {
                if (pos >= len) {
                    return { kind: 'ERR', text: text + '\\', col };
                }
                const esc = take1();
                if (esc !== '"' && esc !== '\\' && esc !== 'n' && esc !== 't') {
                    return { kind: 'ERR', text: text + '\\' + esc, col };
                }
                content += '\\' + esc;
            } else {
                content += ch;
            }
        }
        return { kind: 'ERR', text: text, col };
    }

    function readOp(): Token | null {
        const col = pos + 1;
        const pairs = ['==', '!=', '<=', '>=', '&&', '||'];
        for (const op of pairs) {
            if (line.startsWith(op, pos)) {
                pos += op.length;
                return { kind: 'OP', text: op, col };
            }
        }
        const ch = take1();
        if ('+-*/<>=!(){};'.includes(ch)) {
            return { kind: 'OP', text: ch, col };
        }
        pos--; // unread
        return null;
    }

    function readError(): Token {
        const col = pos + 1;
        const ch = take1();
        return { kind: 'ERR', text: ch, col };
    }

    while (pos < len) {
        skipWhitespace();
        if (pos >= len) break;

        if (line[pos] === ' ' || line[pos] === '\t') {
            pos++;
            continue;
        }

        const id = readId();
        if (id) {
            tokens.push(id);
            continue;
        }

        const int = readInt();
        if (int) {
            if (int.kind === 'ERR') return err(int.col);
            tokens.push(int);
            continue;
        }

        const str = readStr();
        if (str) {
            if (str.kind === 'ERR') return err(str.col);
            tokens.push(str);
            continue;
        }

        const op = readOp();
        if (op) {
            tokens.push(op);
            continue;
        }

        return err(pos + 1);
    }

    return tokens;
}

function formatResult(res: Result): string {
    if (typeof res === 'object' && 'err' in res) {
        return `ERR ${res.err}`;
    }
    return res.map(t => `${t.kind}:${t.text}`).join(' ');
}

function main(): void {
    const readline = require('readline');
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    rl.on('line', (line: string) => {
        const trimmed = line.trimEnd();
        if (trimmed === '') {
            // skip empty or whitespace-only lines
            return;
        }
        const res = tokenizeLine(line, 0);
        console.log(formatResult(res));
    });

    rl.on('close', () => {
        process.exit(0);
    });
}

main();

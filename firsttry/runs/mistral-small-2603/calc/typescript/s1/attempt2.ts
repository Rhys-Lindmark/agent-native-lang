/// <reference types="node" />
import { stdin, stdout } from 'node:process';

type Token = { type: 'int'; value: bigint } | { type: 'op'; value: '+' | '-' | '*' | '/' | '%' } | { type: 'lparen' } | { type: 'rparen' } | { type: 'whitespace' };

function tokenize(line: string): Token[] {
    const tokens: Token[] = [];
    let i = 0;
    while (i < line.length) {
        const c = line[i];
        if (/\s/.test(c)) {
            tokens.push({ type: 'whitespace' });
            i++;
            continue;
        }
        if (c === '+' || c === '-' || c === '*' || c === '/' || c === '%') {
            tokens.push({ type: 'op', value: c as any });
            i++;
            continue;
        }
        if (c === '(') {
            tokens.push({ type: 'lparen' });
            i++;
            continue;
        }
        if (c === ')') {
            tokens.push({ type: 'rparen' });
            i++;
            continue;
        }
        if (/\d/.test(c)) {
            let num = '';
            while (i < line.length && /\d/.test(line[i])) {
                num += line[i];
                i++;
            }
            tokens.push({ type: 'int', value: BigInt(num) });
            continue;
        }
        // Unexpected character -> parse error
        return [];
    }
    return tokens;
}

function parse(tokens: Token[]): { expr: bigint } | null {
    let pos = 0;

    function peek(): Token | null {
        while (pos < tokens.length && tokens[pos].type === 'whitespace') pos++;
        return pos < tokens.length ? tokens[pos] : null;
    }

    function consume(): Token | null {
        while (pos < tokens.length && tokens[pos].type === 'whitespace') pos++;
        if (pos >= tokens.length) return null;
        return tokens[pos++];
    }

    function skipWhitespace() {
        while (pos < tokens.length && tokens[pos].type === 'whitespace') pos++;
    }

    function parseExpr(): bigint | null {
        let left = parseTerm();
        if (left === null) return null;
        while (true) {
            skipWhitespace();
            const opTok = peek();
            if (!opTok || opTok.type !== 'op' || (opTok.value !== '+' && opTok.value !== '-')) break;
            consume();
            const right = parseTerm();
            if (right === null) return null;
            if (opTok.value === '+') left += right;
            else left -= right;
        }
        return left;
    }

    function parseTerm(): bigint | null {
        let left = parseUnary();
        if (left === null) return null;
        while (true) {
            skipWhitespace();
            const opTok = peek();
            if (!opTok || opTok.type !== 'op' || (opTok.value !== '*' && opTok.value !== '/' && opTok.value !== '%')) break;
            consume();
            const right = parseUnary();
            if (right === null) return null;
            if (opTok.value === '*') left *= right;
            else if (opTok.value === '/') {
                if (right === 0n) return null; // division by zero -> parse error overall
                left = left / right;
            } else if (opTok.value === '%') {
                if (right === 0n) return null;
                left = left % right;
            }
        }
        return left;
    }

    function parseUnary(): bigint | null {
        skipWhitespace();
        const opTok = peek();
        if (opTok && opTok.type === 'op' && opTok.value === '-') {
            consume();
            const val = parseUnary();
            if (val === null) return null;
            return -val;
        }
        return parseAtom();
    }

    function parseAtom(): bigint | null {
        skipWhitespace();
        const tok = peek();
        if (!tok) return null;
        if (tok.type === 'int') {
            consume();
            return tok.value;
        }
        if (tok.type === 'lparen') {
            consume();
            const val = parseExpr();
            if (val === null) return null;
            skipWhitespace();
            const close = peek();
            if (!close || close.type !== 'rparen') return null;
            consume();
            return val;
        }
        return null;
    }

    const result = parseExpr();
    return result === null ? null : { expr: result };
}

function evaluateLine(line: string): string {
    const tokens = tokenize(line);
    if (tokens.length === 0) return 'ERR parse';
    const result = parse(tokens);
    if (result === null) return 'ERR parse';
    return result.expr.toString();
}

function main() {
    stdout.write('');
    let buf = '';
    stdin.setEncoding('utf8');
    stdin.on('data', (chunk) => {
        buf += chunk;
        const lines = buf.split('\n');
        buf = lines.pop() || '';
        for (const line of lines) {
            if (line.trim() === '') {
                // ignore blank lines
                continue;
            }
            stdout.write(evaluateLine(line) + '\n');
        }
    });
    stdin.on('end', () => {
        if (buf) {
            // process remaining partial line if any (ignore blank)
            if (buf.trim() !== '') {
                stdout.write(evaluateLine(buf) + '\n');
            }
        }
        stdout.write('');
    });
}

main();

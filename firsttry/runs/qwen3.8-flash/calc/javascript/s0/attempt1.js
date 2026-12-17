const fs = require('fs');

function parseAndEvaluate(input) {
    const s = input.trim();
    if (s === '') return null; // ignore blank lines

    let pos = 0;
    const n = s.length;

    function skipWhitespace() {
        while (pos < n && /\s/.test(s[pos])) pos++;
    }

    function peek() {
        skipWhitespace();
        return pos < n ? s[pos] : null;
    }

    function consume(ch) {
        skipWhitespace();
        if (pos < n && s[pos] === ch) {
            pos++;
            return true;
        }
        return false;
    }

    function expect(ch) {
        if (!consume(ch)) {
            throw new Error('parse');
        }
    }

    function parseExpr() {
        let left = parseTerm();
        while (true) {
            skipWhitespace();
            if (pos < n && (s[pos] === '+' || s[pos] === '-')) {
                const op = s[pos];
                pos++;
                const right = parseTerm();
                if (op === '+') {
                    left = left + right;
                } else {
                    left = left - right;
                }
            } else {
                break;
            }
        }
        return left;
    }

    function parseTerm() {
        let left = parseUnary();
        while (true) {
            skipWhitespace();
            if (pos < n && (s[pos] === '*' || s[pos] === '/' || s[pos] === '%')) {
                const op = s[pos];
                pos++;
                const right = parseUnary();
                if (op === '*') {
                    left = left * right;
                } else if (op === '/') {
                    if (right === 0n) {
                        throw new Error('div0');
                    }
                    // Integer division truncating toward zero
                    // BigInt / in JS already truncates toward zero for negative numbers? 
                    // Let's verify: -7n / 2n => -3n, 7n / -2n => -3n. Yes, BigInt division truncates toward zero.
                    left = left / right;
                } else if (op === '%') {
                    if (right === 0n) {
                        throw new Error('div0');
                    }
                    // Remainder with sign of left operand
                    // In JavaScript, % on BigInt follows the same rule as C99/Python-like? 
                    // Actually, JS % for BigInt returns remainder with sign of dividend.
                    // e.g., -7n % 3n => -1n, 7n % -3n => 1n. This matches the requirement.
                    left = left % right;
                }
            } else {
                break;
            }
        }
        return left;
    }

    function parseUnary() {
        skipWhitespace();
        if (pos < n && s[pos] === '-') {
            pos++;
            const val = parseUnary();
            return -val;
        }
        return parseAtom();
    }

    function parseAtom() {
        skipWhitespace();
        if (pos >= n) {
            throw new Error('parse');
        }
        if (s[pos] === '(') {
            pos++;
            const val = parseExpr();
            expect(')');
            return val;
        }
        // Parse non-negative decimal integer
        const start = pos;
        while (pos < n && /\d/.test(s[pos])) {
            pos++;
        }
        if (start === pos) {
            throw new Error('parse');
        }
        const numStr = s.substring(start, pos);
        return BigInt(numStr);
    }

    try {
        const result = parseExpr();
        skipWhitespace();
        if (pos !== n) {
            throw new Error('parse');
        }
        return result.toString();
    } catch (e) {
        if (e.message === 'parse') {
            return 'ERR parse';
        } else if (e.message === 'div0') {
            return 'ERR div0';
        } else {
            return 'ERR parse';
        }
    }
}

function main() {
    const data = fs.readFileSync(0, 'utf8');
    const lines = data.split(/\r?\n/);
    const outputs = [];
    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '') continue;
        const res = parseAndEvaluate(trimmed);
        if (res !== null) {
            outputs.push(res);
        }
    }
    console.log(outputs.join('\n'));
}

main();

const fs = require('fs');

/**
 * This program implements a recursive descent parser for integer arithmetic.
 * It uses BigInt to handle arbitrary size integers and ensure precision.
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        line = line.trim();
        if (line === "") continue;

        try {
            const tokens = tokenize(line);
            let pos = 0;

            function peek() {
                return tokens[pos];
            }

            function consume() {
                return tokens[pos++];
            }

            // expr := term (('+' | '-') term)*
            function parseExpr() {
                let node = parseTerm();
                while (peek() && (peek().type === 'PLUS' || peek().type === 'MINUS')) {
                    const op = consume().type;
                    const right = parseTerm();
                    node = { type: 'Binary', op, left: node, right };
                }
                return node;
            }

            // term := unary (('*' | '/' | '%') unary)*
            function parseTerm() {
                let node = parseUnary();
                while (peek() && (peek().type === 'MUL' || peek().type === 'DIV' || peek().type === 'MOD')) {
                    const op = consume().type;
                    const right = parseUnary();
                    node = { type: 'Binary', op, left: node, right };
                }
                return node;
            }

            // unary := '-' unary | atom
            function parseUnary() {
                if (peek() && peek().type === 'NEG') {
                    consume();
                    return { type: 'Unary', op: 'NEG', operand: parseUnary() };
                }
                return parseAtom();
            }

            // atom := non-negative decimal integer | '(' expr ')'
            function parseAtom() {
                const token = consume();
                if (!token) throw new Error('parse');
                if (token.type === 'INT') {
                    return { type: 'Literal', value: BigInt(token.value) };
                } else if (token.type === 'LPAREN') {
                    const node = parseExpr();
                    const close = consume();
                    if (!close || close.type !== 'RPAREN') throw new Error('parse');
                    return node;
                } else {
                    throw new Error('parse');
                }
            }

            const ast = parseExpr();
            if (pos !== tokens.length) throw new Error('parse');

            // Evaluation
            function evaluate(node) {
                if (node.type === 'Literal') return node.value;
                if (node.type === 'Unary') return -evaluate(node.operand);
                
                const left = evaluate(node.left);
                const right = evaluate(node.right);

                if (node.op === 'PLUS') return left + right;
                if (node.op === 'MINUS') return left - right;
                if (node.op === 'MUL') return left * right;
                if (node.op === 'DIV' || node.op === 'MOD') {
                    if (right === 0n) throw new Error('div0');
                    return node.op === 'DIV' ? left / right : left % right;
                }
            }

            process.stdout.write(evaluate(ast).toString() + '\n');

        } catch (e) {
            if (e.message === 'parse') {
                process.stdout.write('ERR parse\n');
            } else if (e.message === 'div0') {
                process.stdout.write('ERR div0\n');
            } else {
                process.stdout.write('ERR parse\n');
            }
        }
    }
}

function tokenize(str) {
    const tokens = [];
    let i = 0;
    while (i < str.length) {
        const char = str[i];
        if (/\s/.test(char)) {
            i++;
        } else if (/\d/.test(char)) {
            let num = "";
            while (i < str.length && /\d/.test(str[i])) {
                num += str[i++];
            }
            tokens.push({ type: 'INT', value: num });
        } else if (char === '+') {
            tokens.push({ type: 'PLUS' });
            i++;
        } else if (char === '-') {
            tokens.push({ type: 'NEG' });
            i++;
        } else if (char === '*') {
            tokens.push({ type: 'MUL' });
            i++;
        } else if (char === '/') {
            tokens.push({ type: 'DIV' });
            i++;
        } else if (char === '%') {
            tokens.push({ type: 'MOD' });
            i++;
        } else if (char === '(') {
            tokens.push({ type: 'LPAREN' });
            i++;
        } else if (char === ')') {
            tokens.push({ type: 'RPAREN' });
            i++;
        } else {
            throw new Error('parse');
        }
    }
    return tokens;
}

solve();

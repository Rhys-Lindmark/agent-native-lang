"use strict";

const fs = require('fs');

/**
 * The task requires arbitrary-precision integers (no overflow).
 * JavaScript's BigInt is used for all calculations.
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === "") continue;

        try {
            const tokens = tokenize(trimmed);
            const parser = new Parser(tokens);
            const result = parser.parseExpr();
            
            if (parser.hasNext()) {
                throw new ParseError();
            }
            
            process.stdout.write(result.toString() + '\n');
        } catch (e) {
            if (e instanceof ParseError) {
                process.stdout.write('ERR parse\n');
            } else if (e instanceof DivZeroError) {
                process.stdout.write('ERR div0\n');
            } else {
                // This handles unexpected errors to ensure process exits 0
                process.stdout.write('ERR parse\n');
            }
        }
    }
}

class ParseError extends Error {}
class DivZeroError extends Error {}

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
            tokens.push({ type: 'NUM', value: BigInt(num) });
        } else if ("+-*/%()".includes(char)) {
            tokens.push({ type: 'OP', value: char });
            i++;
        } else {
            throw new ParseError();
        }
    }
    return tokens;
}

class Parser {
    constructor(tokens) {
        this.tokens = tokens;
        this.pos = 0;
    }

    hasNext() {
        return this.pos < this.tokens.length;
    }

    peek() {
        return this.tokens[this.pos];
    }

    eat() {
        return this.tokens[this.pos++];
    }

    // expr := term (('+' | '-') term)*
    parseExpr() {
        let node = this.parseTerm();
        while (this.hasNext() && (this.peek().value === '+' || this.peek().value === '-')) {
            const op = this.eat().value;
            const right = this.parseTerm();
            if (op === '+') node = node + right;
            else node = node - right;
        }
        return node;
    }

    // term := unary (('*' | '/' | '%') unary)*
    parseTerm() {
        let node = this.parseUnary();
        while (this.hasNext() && (this.peek().value === '*' || this.peek().value === '/' || this.peek().value === '%')) {
            const op = this.eat().value;
            const right = this.parseUnary();
            if (op === '*') {
                node = node * right;
            } else {
                if (right === 0n) throw new DivZeroError();
                if (op === '/') {
                    // BigInt division in JS truncates towards zero by default
                    node = node / right;
                } else {
                    // BigInt remainder in JS takes the sign of the dividend
                    node = node % right;
                }
            }
        }
        return node;
    }

    // unary := '-' unary | atom
    parseUnary() {
        if (this.hasNext() && this.peek().value === '-') {
            this.eat();
            return -this.parseUnary();
        }
        return this.parseAtom();
    }

    // atom := non-negative decimal integer | '(' expr ')'
    parseAtom() {
        if (!this.hasNext()) throw new ParseError();
        const token = this.peek();
        if (token.type === 'NUM') {
            this.eat();
            return token.value;
        } else if (token.value === '(') {
            this.eat();
            const node = this.parseExpr();
            if (!this.hasNext() || this.eat().value !== ')') {
                throw new ParseError();
            }
            return node;
        } else {
            throw new ParseError();
        }
    }
}

solve();

import * as fs from 'node:fs';

/**
 * This program implements a recursive descent parser for integer arithmetic
 * using BigInt to handle arbitrary precision and ensure no overflow.
 */

class Parser {
    private tokens: string[];
    private pos: number;

    constructor(input: string) {
        this.tokens = this.tokenize(input);
        this.pos = 0;
    }

    private tokenize(input: string): string[] {
        const tokens: string[] = [];
        let i = 0;
        while (i < input.length) {
            const char = input[i];
            if (/\s/.test(char)) {
                i++;
            } else if (/\d/.test(char)) {
                let num = "";
                while (i < input.length && /\d/.test(input[i])) {
                    num += input[i++];
                }
                tokens.push(num);
            } else if ("+-*/%()".includes(char)) {
                tokens.push(char);
                i++;
            } else {
                // Invalid character
                tokens.push("INVALID");
                i++;
            }
        }
        return tokens;
    }

    private peek() {
        return this.pos < this.tokens.length ? this.tokens[this.pos] : null;
    }

    private consume() {
        return this.tokens[this.pos++];
    }

    // expr := term (('+' | '-') term)*
    public parseExpr(): bigint {
        let node = this.parseTerm();
        while (this.peek() === '+' || this.peek() === '-') {
            const op = this.consume();
            const right = this.parseTerm();
            if (op === '+') node += right;
            else node -= right;
        }
        return node;
    }

    // term := unary (('*' | '/' | '%') unary)*
    private parseTerm(): bigint {
        let node = this.parseUnary();
        while (this.peek() === '*' || this.peek() === '/' || this.peek() === '%') {
            const op = this.consume();
            const right = this.parseUnary();
            if (op === '*') {
                node *= right;
            } else if (op === '/') {
                if (right === 0n) throw new DivByZeroError();
                node /= right; // BigInt division in JS truncates toward zero
            } else {
                if (right === 0n) throw new DivByZeroError();
                node %= right; // BigInt remainder in JS matches the required sign of left operand
            }
        }
        return node;
    }

    // unary := '-' unary | atom
    private parseUnary(): bigint {
        if (this.peek() === '-') {
            this.consume();
            return -this.parseUnary();
        }
        return this.parseAtom();
    }

    // atom := non-negative decimal integer | '(' expr ')'
    private parseAtom(): bigint {
        const token = this.peek();
        if (token === null) throw new ParseError();

        if (token === '(') {
            this.consume();
            const val = this.parseExpr();
            if (this.consume() !== ')') throw new ParseError();
            return val;
        } else if (/^\d+$/.test(token)) {
            this.consume();
            return BigInt(token);
        } else {
            throw new ParseError();
        }
    }

    public evaluate(): string {
        try {
            const result = this.parseExpr();
            if (this.pos !== this.tokens.length) {
                throw new ParseError();
            }
            return result.toString();
        } catch (e) {
            if (e instanceof DivByZeroError) return "ERR div0";
            if (e instanceof ParseError) return "ERR parse";
            throw e;
        }
    }
}

class ParseError extends Error {}
class DivByZeroError extends Error {}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === "") continue;
        
        // We must ensure we don't process trailing empty strings from split
        // but the problem says "ignore blank lines".
        
        const parser = new Parser(line);
        process.stdout.write(parser.evaluate() + "\n");
    }
}

main();

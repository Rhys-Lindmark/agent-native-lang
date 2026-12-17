import * as fs from 'node:fs';
import * as readline from 'node:readline';

/**
 * The grammar is:
 * expr   := term (('+' | '-') term)*
 * term   := unary (('*' | '/' | '%') unary)*
 * unary  := '-' unary | atom
 * atom   := non-negative decimal integer | '(' expr ')'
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

    public parseExpr(): bigint {
        let node = this.parseTerm();
        while (this.peek() === '+' || this.peek() === '-') {
            const op = this.consume();
            const right = this.parseTerm();
            if (op === '+') node = node + right;
            else node = node - right;
        }
        return node;
    }

    private parseTerm(): bigint {
        let node = this.parseUnary();
        while (this.peek() === '*' || this.peek() === '/' || this.peek() === '%') {
            const op = this.consume();
            const right = this.parseUnary();
            if (op === '*') {
                node = node * right;
            } else {
                if (right === 0n) throw new Error("div0");
                if (op === '/') {
                    // BigInt division in JS naturally truncates toward zero
                    node = node / right;
                } else {
                    // BigInt remainder in JS has the sign of the dividend
                    node = node % right;
                }
            }
        }
        return node;
    }

    private parseUnary(): bigint {
        if (this.peek() === '-') {
            this.consume();
            return -this.parseUnary();
        }
        return this.parseAtom();
    }

    private parseAtom(): bigint {
        const token = this.peek();
        if (token === null || token === "INVALID") throw new Error("parse");

        if (token === '(') {
            this.consume();
            const val = this.parseExpr();
            if (this.consume() !== ')') throw new Error("parse");
            return val;
        }

        if (/^\d+$/.test(token)) {
            this.consume();
            return BigInt(token);
        }

        throw new Error("parse");
    }

    public evaluate(): string {
        try {
            const result = this.parseExpr();
            if (this.pos !== this.tokens.length) {
                throw new Error("parse");
            }
            return result.toString();
        } catch (e: any) {
            if (e.message === "div0") return "ERR div0";
            if (e.message === "parse") return "ERR parse";
            return "ERR parse";
        }
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

rl.on('line', (line) => {
    if (line.trim() === "") return;
    const parser = new Parser(line);
    process.stdout.write(parser.evaluate() + "\n");
});

rl.on('close', () => {
    process.exit(0);
});

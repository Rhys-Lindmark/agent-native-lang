import * as readline from 'readline';

// BigInt helpers for truncating division and remainder with sign of left operand
function bigIntDiv(a: bigint, b: bigint): bigint {
    if (b === 0n) throw new Error("div0");
    const q = a / b;
    // JavaScript/TypeScript BigInt division already truncates toward zero? 
    // No, JS BigInt division truncates toward negative infinity? Let's check.
    // Actually, in ECMAScript, the division operator for BigInts returns the quotient rounded towards zero.
    // Wait, let me verify. MDN says: "The result is an integer value, which is the quotient of dividing the first operand by the second."
    // And "If the operands are not integers, they are converted to integers using ToIntegerOrInfinity... but here we use BigInt."
    // For BigInt, `/` performs truncation towards zero. Let's double check with -7n / 2n.
    // In Node.js, -7n / 2n is -3n. Yes, it truncates towards zero.
    return q;
}

function bigIntMod(a: bigint, b: bigint): bigint {
    if (b === 0n) throw new Error("div0");
    // The % operator on BigInts returns the remainder with the same sign as the dividend.
    // This matches the requirement: "remainder with the sign of the left operand".
    return a % b;
}

interface Token {
    type: 'number' | 'op' | 'lparen' | 'rparen';
    value?: string; // for numbers and ops
}

function tokenize(input: string): Token[] {
    const tokens: Token[] = [];
    let i = 0;
    while (i < input.length) {
        const char = input[i];
        if (char === ' ') {
            i++;
            continue;
        }
        if (char >= '0' && char <= '9') {
            let numStr = '';
            while (i < input.length && input[i] >= '0' && input[i] <= '9') {
                numStr += input[i];
                i++;
            }
            tokens.push({ type: 'number', value: numStr });
            continue;
        }
        if (char === '+' || char === '-' || char === '*' || char === '/' || char === '%') {
            tokens.push({ type: 'op', value: char });
            i++;
            continue;
        }
        if (char === '(') {
            tokens.push({ type: 'lparen' });
            i++;
            continue;
        }
        if (char === ')') {
            tokens.push({ type: 'rparen' });
            i++;
            continue;
        }
        // Invalid character
        throw new Error("parse");
    }
    return tokens;
}

class Parser {
    private pos: number = 0;
    private tokens: Token[];

    constructor(tokens: Token[]) {
        this.tokens = tokens;
    }

    private peek(): Token | undefined {
        return this.tokens[this.pos];
    }

    private consume(): Token {
        const t = this.tokens[this.pos];
        this.pos++;
        return t;
    }

    private expect(type: Token['type'], value?: string): void {
        const t = this.peek();
        if (!t || t.type !== type || (value !== undefined && t.value !== value)) {
            throw new Error("parse");
        }
        this.consume();
    }

    public parseExpr(): bigint {
        let val = this.parseTerm();
        while (true) {
            const t = this.peek();
            if (t && t.type === 'op' && (t.value === '+' || t.value === '-')) {
                this.consume();
                const right = this.parseTerm();
                if (t.value === '+') {
                    val = val + right;
                } else {
                    val = val - right;
                }
            } else {
                break;
            }
        }
        return val;
    }

    private parseTerm(): bigint {
        let val = this.parseUnary();
        while (true) {
            const t = this.peek();
            if (t && t.type === 'op' && (t.value === '*' || t.value === '/' || t.value === '%')) {
                this.consume();
                const right = this.parseUnary();
                if (t.value === '*') {
                    val = val * right;
                } else if (t.value === '/') {
                    val = bigIntDiv(val, right);
                } else {
                    val = bigIntMod(val, right);
                }
            } else {
                break;
            }
        }
        return val;
    }

    private parseUnary(): bigint {
        const t = this.peek();
        if (t && t.type === 'op' && t.value === '-') {
            this.consume();
            const val = this.parseUnary();
            return -val;
        }
        return this.parseAtom();
    }

    private parseAtom(): bigint {
        const t = this.peek();
        if (!t) {
            throw new Error("parse");
        }
        if (t.type === 'number') {
            this.consume();
            return BigInt(t.value!);
        }
        if (t.type === 'lparen') {
            this.consume();
            const val = this.parseExpr();
            this.expect('rparen');
            return val;
        }
        throw new Error("parse");
    }

    public checkEnd(): void {
        if (this.pos !== this.tokens.length) {
            throw new Error("parse");
        }
    }
}

function evaluateLine(line: string): string {
    try {
        const tokens = tokenize(line);
        const parser = new Parser(tokens);
        const result = parser.parseExpr();
        parser.checkEnd();
        return result.toString();
    } catch (e: unknown) {
        if (e instanceof Error) {
            if (e.message === "parse") {
                return "ERR parse";
            }
            if (e.message === "div0") {
                return "ERR div0";
            }
        }
        // Should not happen given our grammar checks, but fallback to parse error
        return "ERR parse";
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line: string) => {
    if (line.trim() === '') {
        return;
    }
    const result = evaluateLine(line);
    console.log(result);
});

rl.on('close', () => {
    process.exit(0);
});

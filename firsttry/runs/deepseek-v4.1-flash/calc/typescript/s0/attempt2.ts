import * as readline from 'node:readline';

type Token =
  | { kind: 'num'; value: bigint }
  | { kind: 'op'; value: string }
  | { kind: 'lparen' }
  | { kind: 'rparen' };

function tokenize(line: string): Token[] | null {
  const tokens: Token[] = [];
  let i = 0;
  while (i < line.length) {
    const c = line[i]!;
    if (c === ' ' || c === '\t') {
      i++;
      continue;
    }
    if (c >= '0' && c <= '9') {
      let j = i;
      while (j < line.length && line[j]! >= '0' && line[j]! <= '9') j++;
      tokens.push({ kind: 'num', value: BigInt(line.slice(i, j)) });
      i = j;
      continue;
    }
    if (c === '+' || c === '-' || c === '*' || c === '/' || c === '%') {
      tokens.push({ kind: 'op', value: c });
      i++;
      continue;
    }
    if (c === '(') {
      tokens.push({ kind: 'lparen' });
      i++;
      continue;
    }
    if (c === ')') {
      tokens.push({ kind: 'rparen' });
      i++;
      continue;
    }
    return null;
  }
  return tokens;
}

class ParseError extends Error {}
class DivZeroError extends Error {}

// First pass: syntax-only validation (no evaluation, no div0 checks).
class SyntaxChecker {
  private tokens: Token[];
  private pos: number = 0;
  constructor(tokens: Token[]) {
    this.tokens = tokens;
  }
  private peek(): Token | undefined {
    return this.tokens[this.pos];
  }
  private next(): Token {
    const t = this.tokens[this.pos];
    if (!t) throw new ParseError();
    this.pos++;
    return t;
  }
  checkExpr(): void {
    this.checkTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === 'op' && (t.value === '+' || t.value === '-')) {
        this.pos++;
        this.checkTerm();
      } else break;
    }
  }
  private checkTerm(): void {
    this.checkUnary();
    while (true) {
      const t = this.peek();
      if (t && t.kind === 'op' && (t.value === '*' || t.value === '/' || t.value === '%')) {
        this.pos++;
        this.checkUnary();
      } else break;
    }
  }
  private checkUnary(): void {
    const t = this.peek();
    if (t && t.kind === 'op' && t.value === '-') {
      this.pos++;
      this.checkUnary();
      return;
    }
    this.checkAtom();
  }
  private checkAtom(): void {
    const t = this.next();
    if (t.kind === 'num') return;
    if (t.kind === 'lparen') {
      this.checkExpr();
      const close = this.next();
      if (close.kind !== 'rparen') throw new ParseError();
      return;
    }
    throw new ParseError();
  }
  isAtEnd(): boolean {
    return this.pos === this.tokens.length;
  }
}

// Second pass: evaluation (assumes syntax already validated).
class Evaluator {
  private tokens: Token[];
  private pos: number = 0;
  constructor(tokens: Token[]) {
    this.tokens = tokens;
  }
  private peek(): Token | undefined {
    return this.tokens[this.pos];
  }
  private next(): Token {
    const t = this.tokens[this.pos];
    if (!t) throw new ParseError();
    this.pos++;
    return t;
  }
  evalExpr(): bigint {
    let left = this.evalTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === 'op' && (t.value === '+' || t.value === '-')) {
        this.pos++;
        const right = this.evalTerm();
        left = t.value === '+' ? left + right : left - right;
      } else break;
    }
    return left;
  }
  private evalTerm(): bigint {
    let left = this.evalUnary();
    while (true) {
      const t = this.peek();
      if (t && t.kind === 'op' && (t.value === '*' || t.value === '/' || t.value === '%')) {
        this.pos++;
        const right = this.evalUnary();
        if (t.value === '*') {
          left = left * right;
        } else if (t.value === '/') {
          if (right === 0n) throw new DivZeroError();
          left = left / right;
        } else {
          if (right === 0n) throw new DivZeroError();
          left = left % right;
        }
      } else break;
    }
    return left;
  }
  private evalUnary(): bigint {
    const t = this.peek();
    if (t && t.kind === 'op' && t.value === '-') {
      this.pos++;
      return -this.evalUnary();
    }
    return this.evalAtom();
  }
  private evalAtom(): bigint {
    const t = this.next();
    if (t.kind === 'num') return t.value;
    if (t.kind === 'lparen') {
      const v = this.evalExpr();
      const close = this.next();
      if (close.kind !== 'rparen') throw new ParseError();
      return v;
    }
    throw new ParseError();
  }
}

function evaluateLine(line: string): string {
  const tokens = tokenize(line);
  if (tokens === null || tokens.length === 0) return 'ERR parse';

  // Syntax check first (no evaluation).
  const checker = new SyntaxChecker(tokens);
  try {
    checker.checkExpr();
  } catch (e) {
    if (e instanceof ParseError) return 'ERR parse';
    throw e;
  }
  if (!checker.isAtEnd()) return 'ERR parse';

  // Now evaluate.
  const evaluator = new Evaluator(tokens);
  try {
    const result = evaluator.evalExpr();
    return result.toString();
  } catch (e) {
    if (e instanceof DivZeroError) return 'ERR div0';
    if (e instanceof ParseError) return 'ERR parse';
    throw e;
  }
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });
const out: string[] = [];
rl.on('line', (line: string) => {
  if (line.trim() === '') return;
  out.push(evaluateLine(line));
});
rl.on('close', () => {
  process.stdout.write(out.join('\n') + (out.length > 0 ? '\n' : ''));
});

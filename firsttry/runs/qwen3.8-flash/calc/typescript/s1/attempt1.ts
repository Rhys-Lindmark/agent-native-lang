import * as readline from 'readline';

// BigInt-based integer arithmetic with truncation toward zero for division
// and remainder with sign of left operand.

function bigIntDiv(a: bigint, b: bigint): bigint {
  // Truncate toward zero: matches JS behavior for integers but we use BigInt
  const q = a / b;
  const r = a % b;
  // In JavaScript/TypeScript BigInt division already truncates toward zero? 
  // Actually, BigInt / operator in JS truncates toward zero? Let's verify:
  // -7n / 2n => -3n (truncates toward zero)
  // 7n / -2n => -3n
  // So the built-in / does truncate toward zero for BigInts.
  return q;
}

function bigIntMod(a: bigint, b: bigint): bigint {
  // Remainder with sign of left operand: (a/b)*b + a%b == a
  // Built-in % in JS for BigInt returns remainder with same sign as dividend.
  // -7n % 3n => -1n
  // 7n % -3n => 1n
  return a % b;
}

// Tokenizer
type Token = 
  | { type: 'num'; value: bigint }
  | { type: 'op'; value: '+' | '-' | '*' | '/' | '%' }
  | { type: 'lparen' }
  | { type: 'rparen' };

function tokenize(line: string): Token[] | null {
  const tokens: Token[] = [];
  let i = 0;
  while (i < line.length) {
    const ch = line[i];
    if (ch === ' ') {
      i++;
      continue;
    }
    if (ch >= '0' && ch <= '9') {
      let j = i;
      while (j < line.length && line[j] >= '0' && line[j] <= '9') {
        j++;
      }
      const numStr = line.slice(i, j);
      tokens.push({ type: 'num', value: BigInt(numStr) });
      i = j;
      continue;
    }
    if (ch === '+' || ch === '-' || ch === '*' || ch === '/' || ch === '%') {
      tokens.push({ type: 'op', value: ch });
      i++;
      continue;
    }
    if (ch === '(') {
      tokens.push({ type: 'lparen' });
      i++;
      continue;
    }
    if (ch === ')') {
      tokens.push({ type: 'rparen' });
      i++;
      continue;
    }
    // Invalid character
    return null;
  }
  return tokens;
}

// Parser using recursive descent
class Parser {
  private pos: number = 0;
  constructor(private tokens: Token[]) {}

  parseExpr(): bigint {
    let result = this.parseTerm();
    while (this.pos < this.tokens.length) {
      const tok = this.tokens[this.pos];
      if (tok.type === 'op' && (tok.value === '+' || tok.value === '-')) {
        this.pos++;
        const right = this.parseTerm();
        if (tok.value === '+') {
          result += right;
        } else {
          result -= right;
        }
      } else {
        break;
      }
    }
    return result;
  }

  parseTerm(): bigint {
    let result = this.parseUnary();
    while (this.pos < this.tokens.length) {
      const tok = this.tokens[this.pos];
      if (tok.type === 'op' && (tok.value === '*' || tok.value === '/' || tok.value === '%')) {
        this.pos++;
        const right = this.parseUnary();
        if (tok.value === '*') {
          result *= right;
        } else if (tok.value === '/') {
          if (right === 0n) {
            throw new Error('div0');
          }
          result = bigIntDiv(result, right);
        } else {
          if (right === 0n) {
            throw new Error('div0');
          }
          result = bigIntMod(result, right);
        }
      } else {
        break;
      }
    }
    return result;
  }

  parseUnary(): bigint {
    const tok = this.tokens[this.pos];
    if (tok.type === 'op' && tok.value === '-') {
      this.pos++;
      const val = this.parseUnary();
      return -val;
    }
    return this.parseAtom();
  }

  parseAtom(): bigint {
    if (this.pos >= this.tokens.length) {
      throw new Error('parse');
    }
    const tok = this.tokens[this.pos];
    if (tok.type === 'num') {
      this.pos++;
      return tok.value;
    }
    if (tok.type === 'lparen') {
      this.pos++;
      const val = this.parseExpr();
      if (this.pos >= this.tokens.length || this.tokens[this.pos].type !== 'rparen') {
        throw new Error('parse');
      }
      this.pos++;
      return val;
    }
    throw new Error('parse');
  }

  checkEnd(): void {
    if (this.pos !== this.tokens.length) {
      throw new Error('parse');
    }
  }
}

function evaluateLine(line: string): string {
  const trimmed = line.trim();
  if (trimmed === '') {
    return '';
  }
  
  const tokens = tokenize(trimmed);
  if (tokens === null) {
    return 'ERR parse';
  }
  
  try {
    const parser = new Parser(tokens);
    const result = parser.parseExpr();
    parser.checkEnd();
    return result.toString();
  } catch (e: unknown) {
    if (e instanceof Error) {
      if (e.message === 'parse') {
        return 'ERR parse';
      }
      if (e.message === 'div0') {
        return 'ERR div0';
      }
    }
    return 'ERR parse';
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line: string) => {
  const result = evaluateLine(line);
  if (result !== '') {
    console.log(result);
  }
});

rl.on('close', () => {
  process.exit(0);
});

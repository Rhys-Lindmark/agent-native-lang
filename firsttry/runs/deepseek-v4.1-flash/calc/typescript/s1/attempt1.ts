import * as readline from 'readline';

type Token =
  | { kind: 'num'; value: bigint }
  | { kind: 'op'; value: '+' | '-' | '*' | '/' | '%' }
  | { kind: 'lparen' }
  | { kind: 'rparen' };

function tokenize(line: string): Token[] | null {
  const tokens: Token[] = [];
  let i = 0;
  while (i < line.length) {
    const c = line[i];
    if (c === ' ' || c === '\t' || c === '\r') {
      i++;
      continue;
    }
    if (c >= '0' && c <= '9') {
      let j = i;
      while (j < line.length && line[j] >= '0' && line[j] <= '9') j++;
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

// AST nodes
type Node =
  | { kind: 'num'; value: bigint }
  | { kind: 'neg'; operand: Node }
  | { kind: 'binop'; op: '+' | '-' | '*' | '/' | '%'; left: Node; right: Node };

class ParseError extends Error {}

function parse(tokens: Token[]): Node {
  let pos = 0;

  function peek(): Token | undefined {
    return tokens[pos];
  }

  function expect(kind: Token['kind']): Token {
    const t = tokens[pos];
    if (!t || t.kind !== kind) {
      throw new ParseError();
    }
    pos++;
    return t;
  }

  function parseExpr(): Node {
    let left = parseTerm();
    while (true) {
      const t = peek();
      if (t && t.kind === 'op' && (t.value === '+' || t.value === '-')) {
        pos++;
        const right = parseTerm();
        left = { kind: 'binop', op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  function parseTerm(): Node {
    let left = parseUnary();
    while (true) {
      const t = peek();
      if (t && t.kind === 'op' && (t.value === '*' || t.value === '/' || t.value === '%')) {
        pos++;
        const right = parseUnary();
        left = { kind: 'binop', op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  function parseUnary(): Node {
    const t = peek();
    if (t && t.kind === 'op' && t.value === '-') {
      pos++;
      const operand = parseUnary();
      return { kind: 'neg', operand };
    }
    return parseAtom();
  }

  function parseAtom(): Node {
    const t = peek();
    if (!t) throw new ParseError();
    if (t.kind === 'num') {
      pos++;
      return { kind: 'num', value: t.value };
    }
    if (t.kind === 'lparen') {
      pos++;
      const inner = parseExpr();
      expect('rparen');
      return inner;
    }
    throw new ParseError();
  }

  const result = parseExpr();
  if (pos !== tokens.length) throw new ParseError();
  return result;
}

class DivZeroError extends Error {}

function evalNode(node: Node): bigint {
  switch (node.kind) {
    case 'num':
      return node.value;
    case 'neg':
      return -evalNode(node.operand);
    case 'binop': {
      const a = evalNode(node.left);
      const b = evalNode(node.right);
      switch (node.op) {
        case '+':
          return a + b;
        case '-':
          return a - b;
        case '*':
          return a * b;
        case '/': {
          if (b === 0n) throw new DivZeroError();
          return a / b; // BigInt division truncates toward zero
        }
        case '%': {
          if (b === 0n) throw new DivZeroError();
          return a % b; // BigInt remainder has sign of left operand
        }
      }
    }
  }
}

function processLine(line: string): string {
  if (line.trim() === '') return '';
  const tokens = tokenize(line);
  if (tokens === null) return 'ERR parse';
  let ast: Node;
  try {
    ast = parse(tokens);
  } catch (e) {
    if (e instanceof ParseError) return 'ERR parse';
    throw e;
  }
  try {
    const result = evalNode(ast);
    return result.toString();
  } catch (e) {
    if (e instanceof DivZeroError) return 'ERR div0';
    throw e;
  }
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

rl.on('line', (line: string) => {
  const out = processLine(line);
  if (out !== '') {
    process.stdout.write(out + '\n');
  }
});

rl.on('close', () => {
  process.exit(0);
});

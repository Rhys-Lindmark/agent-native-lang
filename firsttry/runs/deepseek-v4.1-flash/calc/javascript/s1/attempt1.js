'use strict';

const fs = require('fs');

function tokenize(line) {
  const tokens = [];
  let i = 0;
  const n = line.length;
  while (i < n) {
    const c = line[i];
    if (c === ' ' || c === '\t' || c === '\r') {
      i++;
    } else if (c === '+' || c === '-' || c === '*' || c === '/' || c === '%' || c === '(' || c === ')') {
      tokens.push({ type: 'op', value: c });
      i++;
    } else if (c >= '0' && c <= '9') {
      let j = i;
      while (j < n && line[j] >= '0' && line[j] <= '9') j++;
      tokens.push({ type: 'num', value: BigInt(line.slice(i, j)) });
      i = j;
    } else {
      return null;
    }
  }
  return tokens;
}

class Parser {
  constructor(tokens) {
    this.tokens = tokens;
    this.pos = 0;
  }
  peek() {
    return this.pos < this.tokens.length ? this.tokens[this.pos] : null;
  }
  next() {
    return this.tokens[this.pos++];
  }
  parseExpr() {
    let node = this.parseTerm();
    if (!node) return null;
    while (true) {
      const t = this.peek();
      if (t && t.type === 'op' && (t.value === '+' || t.value === '-')) {
        this.next();
        const rhs = this.parseTerm();
        if (!rhs) return null;
        node = { type: 'bin', op: t.value, left: node, right: rhs };
      } else break;
    }
    return node;
  }
  parseTerm() {
    let node = this.parseUnary();
    if (!node) return null;
    while (true) {
      const t = this.peek();
      if (t && t.type === 'op' && (t.value === '*' || t.value === '/' || t.value === '%')) {
        this.next();
        const rhs = this.parseUnary();
        if (!rhs) return null;
        node = { type: 'bin', op: t.value, left: node, right: rhs };
      } else break;
    }
    return node;
  }
  parseUnary() {
    const t = this.peek();
    if (t && t.type === 'op' && t.value === '-') {
      this.next();
      const operand = this.parseUnary();
      if (!operand) return null;
      return { type: 'neg', operand };
    }
    return this.parseAtom();
  }
  parseAtom() {
    const t = this.peek();
    if (!t) return null;
    if (t.type === 'num') {
      this.next();
      return { type: 'num', value: t.value };
    }
    if (t.type === 'op' && t.value === '(') {
      this.next();
      const inner = this.parseExpr();
      if (!inner) return null;
      const close = this.peek();
      if (!close || close.type !== 'op' || close.value !== ')') return null;
      this.next();
      return inner;
    }
    return null;
  }
}

class DivZero extends Error {}

function evaluate(node) {
  switch (node.type) {
    case 'num':
      return node.value;
    case 'neg': {
      const v = evaluate(node.operand);
      return -v;
    }
    case 'bin': {
      const a = evaluate(node.left);
      const b = evaluate(node.right);
      switch (node.op) {
        case '+': return a + b;
        case '-': return a - b;
        case '*': return a * b;
        case '/': {
          if (b === 0n) throw new DivZero();
          return a / b;
        }
        case '%': {
          if (b === 0n) throw new DivZero();
          return a % b;
        }
      }
    }
  }
  throw new Error('bad node');
}

function processLine(line) {
  const tokens = tokenize(line);
  if (tokens === null) return 'ERR parse';
  const parser = new Parser(tokens);
  const ast = parser.parseExpr();
  if (!ast || parser.pos !== tokens.length) return 'ERR parse';
  try {
    return evaluate(ast).toString();
  } catch (e) {
    if (e instanceof DivZero) return 'ERR div0';
    throw e;
  }
}

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    input = '';
  }
  const lines = input.split('\n');
  const out = [];
  for (const rawLine of lines) {
    const line = rawLine.replace(/\r$/, '');
    if (line.trim() === '') continue;
    out.push(processLine(line));
  }
  if (out.length > 0) {
    process.stdout.write(out.join('\n') + '\n');
  }
}

main();

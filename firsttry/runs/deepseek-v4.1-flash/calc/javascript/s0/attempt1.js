const fs = require('fs');

function tokenize(line) {
  const tokens = [];
  let i = 0;
  while (i < line.length) {
    const c = line[i];
    if (c === ' ' || c === '\t' || c === '\r') {
      i++;
      continue;
    }
    if (c === '+' || c === '-' || c === '*' || c === '/' || c === '%' || c === '(' || c === ')') {
      tokens.push(c);
      i++;
      continue;
    }
    if (c >= '0' && c <= '9') {
      let j = i;
      while (j < line.length && line[j] >= '0' && line[j] <= '9') j++;
      tokens.push(line.slice(i, j));
      i = j;
      continue;
    }
    return null;
  }
  return tokens;
}

function parse(tokens) {
  let pos = 0;

  function peek() {
    return pos < tokens.length ? tokens[pos] : null;
  }

  function parseExpr() {
    let left = parseTerm();
    if (left === null) return null;
    while (true) {
      const t = peek();
      if (t === '+' || t === '-') {
        pos++;
        const right = parseTerm();
        if (right === null) return null;
        left = { op: t, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  function parseTerm() {
    let left = parseUnary();
    if (left === null) return null;
    while (true) {
      const t = peek();
      if (t === '*' || t === '/' || t === '%') {
        pos++;
        const right = parseUnary();
        if (right === null) return null;
        left = { op: t, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  function parseUnary() {
    const t = peek();
    if (t === '-') {
      pos++;
      const operand = parseUnary();
      if (operand === null) return null;
      return { op: 'neg', operand };
    }
    return parseAtom();
  }

  function parseAtom() {
    const t = peek();
    if (t === null) return null;
    if (t === '(') {
      pos++;
      const e = parseExpr();
      if (e === null) return null;
      if (peek() !== ')') return null;
      pos++;
      return e;
    }
    if (/^[0-9]+$/.test(t)) {
      pos++;
      return { op: 'num', value: BigInt(t) };
    }
    return null;
  }

  const result = parseExpr();
  if (result === null) return null;
  if (pos !== tokens.length) return null;
  return result;
}

class DivZero extends Error {}

function evaluate(node) {
  switch (node.op) {
    case 'num':
      return node.value;
    case 'neg':
      return -evaluate(node.operand);
    case '+':
      return evaluate(node.left) + evaluate(node.right);
    case '-':
      return evaluate(node.left) - evaluate(node.right);
    case '*':
      return evaluate(node.left) * evaluate(node.right);
    case '/': {
      const a = evaluate(node.left);
      const b = evaluate(node.right);
      if (b === 0n) throw new DivZero();
      return a / b;
    }
    case '%': {
      const a = evaluate(node.left);
      const b = evaluate(node.right);
      if (b === 0n) throw new DivZero();
      return a % b;
    }
  }
  throw new Error('unknown');
}

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split('\n');
  const out = [];
  for (const rawLine of lines) {
    const line = rawLine.replace(/\r$/, '').trim();
    if (line === '') continue;
    const tokens = tokenize(line);
    if (tokens === null) {
      out.push('ERR parse');
      continue;
    }
    const ast = parse(tokens);
    if (ast === null) {
      out.push('ERR parse');
      continue;
    }
    try {
      const result = evaluate(ast);
      out.push(result.toString());
    } catch (e) {
      if (e instanceof DivZero) {
        out.push('ERR div0');
      } else {
        out.push('ERR parse');
      }
    }
  }
  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

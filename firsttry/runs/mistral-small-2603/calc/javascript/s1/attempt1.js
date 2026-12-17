#!/usr/bin/env node
'use strict';

const fs = require('fs');

function parseExpression(line) {
  let pos = 0;
  function skipWhitespace() {
    while (pos < line.length && /\s/.test(line[pos])) pos++;
  }

  function peek() {
    skipWhitespace();
    return pos < line.length ? line[pos] : null;
  }

  function consume(ch) {
    skipWhitespace();
    if (pos >= line.length || line[pos] !== ch) throw new Error('parse');
    pos++;
  }

  function parseUnary(): bigint {
    skipWhitespace();
    if (peek() === '-') {
      consume('-');
      return -parseUnary();
    }
    if (peek() === '(') {
      consume('(');
      const expr = parseExpression();
      consume(')');
      return expr;
    }
    return parseAtom();
  }

  function parseAtom(): bigint {
    skipWhitespace();
    if (pos >= line.length) throw new Error('parse');
    let numStr = '';
    while (pos < line.length && /\d/.test(line[pos])) {
      numStr += line[pos++];
    }
    if (numStr === '') throw new Error('parse');
    return BigInt(numStr);
  }

  function parseTerm(): bigint {
    let left = parseUnary();
    while (true) {
      skipWhitespace();
      const op = peek();
      if (op !== '*' && op !== '/' && op !== '%') break;
      consume(op);
      const right = parseUnary();
      switch (op) {
        case '*':
          left *= right;
          break;
        case '/':
          if (right === 0n) throw new Error('div0');
          left = left / right;
          break;
        case '%':
          if (right === 0n) throw new Error('div0');
          left %= right;
          break;
      }
    }
    return left;
  }

  function parseExpression(): bigint {
    let left = parseTerm();
    while (true) {
      skipWhitespace();
      const op = peek();
      if (op !== '+' && op !== '-') break;
      consume(op);
      const right = parseTerm();
      left = op === '+' ? left + right : left - right;
    }
    skipWhitespace();
    if (pos < line.length) throw new Error('parse');
    return left;
  }

  try {
    return parseExpression();
  } catch (e) {
    throw e.message === 'parse' ? new Error('parse') : new Error('div0');
  }
}

function evaluateLine(line) {
  if (/^\s*$/.test(line)) return null; // blank line
  try {
    return parseExpression(line).toString();
  } catch (e) {
    return e.message === 'parse' ? 'ERR parse' : 'ERR div0';
  }
}

function main() {
  const input = fs.readFileSync(0, 'utf-8');
  for (const line of input.split(/\r?\n/)) {
    const result = evaluateLine(line);
    if (result !== null) console.log(result);
  }
}

main();

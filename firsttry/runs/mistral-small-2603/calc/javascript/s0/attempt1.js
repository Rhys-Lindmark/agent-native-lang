#!/usr/bin/env node
'use strict';

const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line) => {
  if (line.trim() === '') return;

  try {
    const result = parseExpr(line);
    console.log(result.toString());
  } catch (e) {
    if (e.message === 'parse') {
      console.log('ERR parse');
    } else if (e.message === 'div0') {
      console.log('ERR div0');
    } else {
      console.log('ERR parse');
    }
  }
});

rl.on('close', () => {
  process.exit(0);
});

function parseExpr(s) {
  let pos = 0;
  const expr = parseExprRecursive(s, pos);
  if (pos !== s.length) throw new Error('parse');
  return expr;
}

function parseExprRecursive(s, start) {
  let pos = start;
  let result = parseTerm(s, pos);
  pos = result.pos;

  while (pos < s.length) {
    const char = s[pos];
    if (char === '+' || char === '-') {
      const op = char;
      pos++;
      const nextTerm = parseTerm(s, pos);
      pos = nextTerm.pos;

      if (op === '+') {
        result.value += nextTerm.value;
      } else {
        result.value -= nextTerm.value;
      }
    } else {
      break;
    }
  }

  return { value: result.value, pos };
}

function parseTerm(s, start) {
  let pos = start;
  let result = parseUnary(s, pos);
  pos = result.pos;

  while (pos < s.length) {
    const char = s[pos];
    if (char === '*' || char === '/' || char === '%') {
      const op = char;
      pos++;
      const nextUnary = parseUnary(s, pos);
      pos = nextUnary.pos;

      if (op === '*') {
        result.value *= nextUnary.value;
      } else if (op === '/') {
        if (nextUnary.value === 0) throw new Error('div0');
        result.value = Math.trunc(result.value / nextUnary.value);
      } else if (op === '%') {
        if (nextUnary.value === 0) throw new Error('div0');
        result.value %= nextUnary.value;
      }
    } else {
      break;
    }
  }

  return { value: result.value, pos };
}

function parseUnary(s, start) {
  let pos = start;

  if (s[pos] === '-') {
    pos++;
    const unary = parseUnary(s, pos);
    return { value: -unary.value, pos: unary.pos };
  } else {
    return parseAtom(s, pos);
  }
}

function parseAtom(s, start) {
  let pos = start;

  if (s[pos] === '(') {
    pos++;
    const expr = parseExpr(s.substring(pos));
    pos += expr.pos;
    if (pos >= s.length || s[pos] !== ')') throw new Error('parse');
    pos++;
    return { value: expr.value, pos };
  } else {
    const match = s.substring(pos).match(/^\d+/);
    if (!match) throw new Error('parse');
    const numStr = match[0];
    const num = BigInt(numStr);
    return { value: num, pos: pos + numStr.length };
  }
}

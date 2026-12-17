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
    if (result.pos !== line.length) throw new Error('parse');
    console.log(result.value.toString());
  } catch (e) {
    console.log(e.message === 'parse' ? 'ERR parse' : 'ERR div0');
  }
});

rl.on('close', () => {
  process.exit(0);
});

function parseExpr(s) {
  let pos = 0;
  let result = parseTerm(s, pos);
  pos = result.pos;

  while (pos < s.length) {
    const op = s[pos];
    if (op === '+' || op === '-') {
      pos++;
      const term = parseTerm(s, pos);
      pos = term.pos;

      if (op === '+') {
        result.value += term.value;
      } else {
        result.value -= term.value;
      }
      result.pos = pos;
    } else {
      break;
    }
  }

  return result;
}

function parseTerm(s, pos) {
  let result = parseUnary(s, pos);
  pos = result.pos;

  while (pos < s.length) {
    const op = s[pos];
    if (op === '*' || op === '/' || op === '%') {
      pos++;
      const unary = parseUnary(s, pos);
      pos = unary.pos;

      if (op === '*') {
        result.value *= unary.value;
      } else if (op === '/') {
        if (unary.value === 0n) throw new Error('div0');
        result.value = result.value / unary.value;
      } else if (op === '%') {
        if (unary.value === 0n) throw new Error('div0');
        result.value %= unary.value;
      }
      result.pos = pos;
    } else {
      break;
    }
  }

  return result;
}

function parseUnary(s, pos) {
  if (pos >= s.length) throw new Error('parse');

  if (s[pos] === '-') {
    pos++;
    const unary = parseUnary(s, pos);
    return { value: -unary.value, pos: unary.pos };
  } else {
    return parseAtom(s, pos);
  }
}

function parseAtom(s, pos) {
  if (pos >= s.length) throw new Error('parse');

  if (s[pos] === '(') {
    pos++;
    const expr = parseExpr(s.substr(pos));
    pos += expr.pos;
    if (pos >= s.length || s[pos] !== ')') throw new Error('parse');
    pos++;
    return { value: expr.value, pos };
  } else {
    const match = s.substring(pos).match(/^\d+/);
    if (!match) throw new Error('parse');
    const num = BigInt(match[0]);
    return { value: num, pos: pos + match[0].length };
  }
}

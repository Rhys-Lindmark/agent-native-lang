'use strict';

const fs = require('fs');

const VALUES = [
  [1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'],
  [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'],
  [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']
];

function toRoman(n) {
  if (!Number.isInteger(n) || n < 1 || n > 3999) return null;
  let s = '';
  for (const [v, sym] of VALUES) {
    while (n >= v) { s += sym; n -= v; }
  }
  return s;
}

function fromRoman(s) {
  if (typeof s !== 'string' || s.length === 0) return null;
  // validate canonical: convert back and compare
  let n = 0;
  let i = 0;
  while (i < s.length) {
    let matched = false;
    for (const [v, sym] of VALUES) {
      if (s.startsWith(sym, i)) {
        n += v;
        i += sym.length;
        matched = true;
        break;
      }
    }
    if (!matched) return null;
  }
  if (n < 1 || n > 3999) return null;
  if (toRoman(n) !== s) return null;
  return n;
}

function isValidDecimal(tok) {
  return /^[1-9][0-9]*$/.test(tok);
}

function handleLine(line) {
  const tokens = line.split(' ').filter(t => t.length > 0);
  if (tokens.length === 0) return null;
  const cmd = tokens[0];
  if (cmd === 'toroman') {
    if (tokens.length !== 2) return 'ERR';
    if (!isValidDecimal(tokens[1])) return 'ERR';
    const n = parseInt(tokens[1], 10);
    const r = toRoman(n);
    return r === null ? 'ERR' : r;
  } else if (cmd === 'fromroman') {
    if (tokens.length !== 2) return 'ERR';
    const n = fromRoman(tokens[1]);
    return n === null ? 'ERR' : String(n);
  } else if (cmd === 'add') {
    if (tokens.length !== 3) return 'ERR';
    const a = fromRoman(tokens[1]);
    const b = fromRoman(tokens[2]);
    if (a === null || b === null) return 'ERR';
    const sum = a + b;
    const r = toRoman(sum);
    return r === null ? 'ERR' : r;
  } else {
    return 'ERR';
  }
}

function main() {
  const data = fs.readFileSync(0, 'utf8');
  const lines = data.split(/\r?\n/);
  const out = [];
  for (const line of lines) {
    if (line.trim() === '') continue;
    const res = handleLine(line);
    if (res !== null) out.push(res);
  }
  if (out.length > 0) process.stdout.write(out.join('\n') + '\n');
  process.exit(0);
}

main();

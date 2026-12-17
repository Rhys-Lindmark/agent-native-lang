'use strict';

const fs = require('fs');

const VALUES = [
  [1000, 'M'],
  [900, 'CM'],
  [500, 'D'],
  [400, 'CD'],
  [100, 'C'],
  [90, 'XC'],
  [50, 'L'],
  [40, 'XL'],
  [10, 'X'],
  [9, 'IX'],
  [5, 'V'],
  [4, 'IV'],
  [1, 'I'],
];

function toRoman(n) {
  if (!Number.isInteger(n) || n < 1 || n > 3999) return null;
  let out = '';
  for (const [v, s] of VALUES) {
    while (n >= v) {
      out += s;
      n -= v;
    }
  }
  return out;
}

function fromRoman(s) {
  if (typeof s !== 'string' || s.length === 0) return null;
  // Must match canonical form exactly
  let val = 0;
  let i = 0;
  for (const [v, r] of VALUES) {
    while (s.startsWith(r, i)) {
      val += v;
      i += r.length;
    }
  }
  if (i !== s.length) return null;
  if (val < 1 || val > 3999) return null;
  // Verify canonical: toRoman(val) should equal s
  if (toRoman(val) !== s) return null;
  return val;
}

function isValidIntegerToken(t) {
  return /^[1-9][0-9]*$/.test(t);
}

function processLine(line) {
  const tokens = line.split(' ');
  if (tokens.length === 0) return null;
  const cmd = tokens[0];

  if (cmd === 'toroman') {
    if (tokens.length !== 2) return 'ERR';
    const t = tokens[1];
    if (!isValidIntegerToken(t)) return 'ERR';
    const n = Number(t);
    if (!Number.isSafeInteger(n)) return 'ERR';
    const r = toRoman(n);
    return r === null ? 'ERR' : r;
  }

  if (cmd === 'fromroman') {
    if (tokens.length !== 2) return 'ERR';
    const v = fromRoman(tokens[1]);
    return v === null ? 'ERR' : String(v);
  }

  if (cmd === 'add') {
    if (tokens.length !== 3) return 'ERR';
    const a = fromRoman(tokens[1]);
    if (a === null) return 'ERR';
    const b = fromRoman(tokens[2]);
    if (b === null) return 'ERR';
    const sum = a + b;
    if (sum < 1 || sum > 3999) return 'ERR';
    return toRoman(sum);
  }

  return 'ERR';
}

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    input = '';
  }
  const lines = input.split(/\r?\n/);
  const out = [];
  for (const raw of lines) {
    const line = raw;
    if (line.trim() === '') continue;
    const res = processLine(line);
    if (res !== null) out.push(res);
  }
  if (out.length > 0) {
    process.stdout.write(out.join('\n') + '\n');
  }
}

main();
process.exit(0);

'use strict';

const fs = require('fs');

function encode(s) {
  let result = '';
  let i = 0;
  while (i < s.length) {
    let j = i;
    while (j < s.length && s[j] === s[i]) j++;
    result += (j - i) + s[i];
    i = j;
  }
  return result;
}

function decode(s) {
  let result = '';
  let i = 0;
  const isLetter = (c) => (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
  const isDigit = (c) => c >= '0' && c <= '9';

  while (i < s.length) {
    // parse count
    let start = i;
    if (!isDigit(s[i])) return null;
    if (s[i] === '0') return null; // no leading zero, and count >= 1
    while (i < s.length && isDigit(s[i])) i++;
    const countStr = s.slice(start, i);
    if (i >= s.length) return null; // need a letter
    const ch = s[i];
    if (!isLetter(ch)) return null;
    i++;
    const count = parseInt(countStr, 10);
    if (!Number.isFinite(count) || count < 1) return null;
    result += ch.repeat(count);
  }
  return result;
}

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split('\n');
  const out = [];
  for (let line of lines) {
    if (line.endsWith('\r')) line = line.slice(0, -1);
    if (line.length === 0) continue;
    if (line.length >= 1 && line[0] === 'E' && line[1] === ' ') {
      out.push(encode(line.slice(2)));
    } else if (line.length >= 1 && line[0] === 'D' && line[1] === ' ') {
      const decoded = decode(line.slice(2));
      out.push(decoded === null ? 'ERR' : decoded);
    } else {
      // Not specified; treat as ERR for safety
      out.push('ERR');
    }
  }
  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

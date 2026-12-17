'use strict';

const fs = require('fs');

const input = fs.readFileSync(0, 'utf8');
const lines = input.split('\n');

const pairs = { ')': '(', ']': '[', '}': '{', '>': '<' };
const openers = new Set(['(', '[', '{', '<']);

const out = [];

for (let raw of lines) {
  // handle possible \r from CRLF
  if (raw.endsWith('\r')) raw = raw.slice(0, -1);

  // skip completely empty lines
  if (raw.length === 0) continue;

  const stack = []; // { char, col }
  let errorCol = -1;
  let maxDepth = 0;

  for (let i = 0; i < raw.length; i++) {
    const ch = raw[i];
    const col = i + 1;

    if (openers.has(ch)) {
      stack.push({ char: ch, col });
      if (stack.length > maxDepth) maxDepth = stack.length;
    } else if (ch in pairs) {
      const expected = pairs[ch];
      if (stack.length === 0 || stack[stack.length - 1].char !== expected) {
        errorCol = col;
        break;
      }
      stack.pop();
    }
  }

  if (errorCol !== -1) {
    out.push(`ERR ${errorCol}`);
  } else if (stack.length > 0) {
    out.push(`ERR ${stack[stack.length - 1].col}`);
  } else {
    out.push(`OK ${maxDepth}`);
  }
}

process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
process.exit(0);

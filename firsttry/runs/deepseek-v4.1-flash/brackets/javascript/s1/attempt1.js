'use strict';

const fs = require('fs');

const input = fs.readFileSync(0, 'utf8');
const lines = input.split('\n');

const OPEN = { '(': ')', '[': ']', '{': '}', '<': '>' };
const CLOSE = { ')': '(', ']': '[', '}': '{', '>': '<' };

const out = [];

for (const line of lines) {
  // Skip completely empty lines
  if (line.length === 0) continue;

  // Build stack of open brackets with their columns (1-based)
  const stack = [];
  let errorCol = -1;

  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch in OPEN) {
      stack.push({ ch, col: i + 1 });
    } else if (ch in CLOSE) {
      if (stack.length === 0 || stack[stack.length - 1].ch !== CLOSE[ch]) {
        errorCol = i + 1;
        break;
      }
      stack.pop();
    }
  }

  if (errorCol !== -1) {
    out.push('ERR ' + errorCol);
  } else if (stack.length > 0) {
    out.push('ERR ' + stack[stack.length - 1].col);
  } else {
    // Compute maximum nesting depth
    let depth = 0;
    let maxDepth = 0;
    for (let i = 0; i < line.length; i++) {
      const ch = line[i];
      if (ch in OPEN) {
        depth++;
        if (depth > maxDepth) maxDepth = depth;
      } else if (ch in CLOSE) {
        depth--;
      }
    }
    out.push('OK ' + maxDepth);
  }
}

process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
process.exit(0);

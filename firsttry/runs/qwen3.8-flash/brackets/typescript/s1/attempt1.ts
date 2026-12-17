#!/usr/bin/env node

import * as readline from 'readline';

const OPENERS = new Set(['(', '[', '{', '<']);
const CLOSERS = new Set([')', ']', '}', '>']);
const MATCH: Record<string, string> = {
  ')': '(',
  ']': '[',
  '}': '{',
  '>': '<',
};

function checkLine(line: string): string {
  if (line.length === 0) {
    return ''; // Skip empty lines
  }

  const stack: { char: string; col: number }[] = [];
  let maxDepth = 0;

  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    const col = i + 1; // 1-based column

    if (OPENERS.has(ch)) {
      stack.push({ char: ch, col });
      if (stack.length > maxDepth) {
        maxDepth = stack.length;
      }
    } else if (CLOSERS.has(ch)) {
      if (stack.length === 0) {
        return `ERR ${col}`;
      }
      const top = stack[stack.length - 1];
      if (top.char !== MATCH[ch]) {
        return `ERR ${col}`;
      }
      stack.pop();
    }
    // Other characters are ignored
  }

  if (stack.length > 0) {
    // The most recently opened unclosed bracket is at the top of the stack
    const lastUnclosed = stack[stack.length - 1];
    return `ERR ${lastUnclosed.col}`;
  }

  return `OK ${maxDepth}`;
}

async function main() {
  const rl = readline.createInterface({
    input: process.stdin,
    output: undefined,
    terminal: false,
  });

  for await (const line of rl) {
    // Each input line is one string. If it's completely empty, skip.
    if (line === '') {
      continue;
    }
    const result = checkLine(line);
    console.log(result);
  }
}

main().catch(() => {
  process.exit(0);
});

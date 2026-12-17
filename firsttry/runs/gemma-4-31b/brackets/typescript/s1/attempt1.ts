import * as readline from 'node:readline';

/**
 * Bracket Balance Checker
 * 
 * This program reads from stdin line by line.
 * It tracks the nesting of (), [], {}, and <>.
 * 
 * Constraints:
 * - Compiled with: tsc --strict --target es2022 --module nodenext
 * - Runtime: Node 22
 * - Module: CommonJS (no package.json)
 */

const pairs: Record<string, string> = {
  ')': '(',
  ']': '[',
  '}': '{',
  '>': '<',
};

const openers = new Set(['(', '[', '{', '<']);

interface StackElement {
  char: string;
  col: number;
}

function processLine(line: string): string {
  if (line.length === 0) return "";

  const stack: StackElement[] = [];
  let maxDepth = 0;

  for (let i = 0; i < line.length; i++) {
    const char = line[i];
    const col = i + 1;

    if (openers.has(char)) {
      stack.push({ char, col });
      if (stack.length > maxDepth) {
        maxDepth = stack.length;
      }
    } else if (pairs[char]) {
      const last = stack.pop();
      if (!last || last.char !== pairs[char]) {
        return `ERR ${col}`;
      }
    }
  }

  if (stack.length > 0) {
    // If scan ends with unclosed openers, 
    // return the column of the most recently opened one.
    const lastOpen = stack.pop()!;
    return `ERR ${lastOpen.col}`;
  }

  return `OK ${maxDepth}`;
}

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false,
});

rl.on('line', (line) => {
  // Skip completely empty lines
  if (line.length === 0) return;
  
  const result = processLine(line);
  if (result) {
    process.stdout.write(result + '\n');
  }
});

rl.on('close', () => {
  process.exit(0);
});

import * as readline from 'readline';

const pairs: Record<string, string> = {
  ')': '(',
  ']': '[',
  '}': '{',
  '>': '<',
};

const openers: Set<string> = new Set(['(', '[', '{', '<']);

function checkLine(line: string): string {
  if (line.length === 0) {
    return ''; // skip empty lines
  }

  const stack: Array<{ char: string; col: number }> = [];
  let maxDepth = 0;

  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    const col = i + 1; // 1-based column

    if (openers.has(ch)) {
      stack.push({ char: ch, col });
      if (stack.length > maxDepth) {
        maxDepth = stack.length;
      }
    } else if (pairs[ch] !== undefined) {
      // It's a closing bracket
      if (stack.length === 0 || stack[stack.length - 1].char !== pairs[ch]) {
        return `ERR ${col}`;
      }
      stack.pop();
    }
    // other characters are ignored
  }

  if (stack.length > 0) {
    // Return the column of the most recently opened unclosed bracket
    const lastUnclosed = stack[stack.length - 1];
    return `ERR ${lastUnclosed.col}`;
  }

  return `OK ${maxDepth}`;
}

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false,
});

rl.on('line', (line: string) => {
  const result = checkLine(line);
  if (result !== '') {
    console.log(result);
  }
});

rl.on('close', () => {
  process.exit(0);
});

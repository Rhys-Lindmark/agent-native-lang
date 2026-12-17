const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line) => {
  if (line.length === 0) {
    console.log('OK 0');
    return;
  }

  let stack = [];
  let maxDepth = 0;
  let errCol = null;

  for (let col = 0; col < line.length; col++) {
    const ch = line[col];
    if (ch === '(' || ch === '[' || ch === '{' || ch === '<') {
      stack.push({ char: ch, col: col + 1 });
      maxDepth = Math.max(maxDepth, stack.length);
    } else if (ch === ')' || ch === ']' || ch === '}' || ch === '>') {
      if (stack.length === 0) {
        errCol = col + 1;
        break;
      }
      const last = stack.pop();
      const expected = last.char;
      let match;
      switch (ch) {
        case ')': match = '('; break;
        case ']': match = '['; break;
        case '}': match = '{'; break;
        case '>': match = '<'; break;
      }
      if (expected !== match) {
        errCol = col + 1;
        break;
      }
    }
  }

  if (errCol !== null) {
    console.log(`ERR ${errCol}`);
  } else if (stack.length > 0) {
    console.log(`ERR ${stack[stack.length - 1].col}`);
  } else {
    console.log(`OK ${maxDepth}`);
  }
});

rl.on('close', () => {
  process.exit(0);
});

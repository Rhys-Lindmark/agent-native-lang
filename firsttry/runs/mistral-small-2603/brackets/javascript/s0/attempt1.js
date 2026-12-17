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

  const stack = [];
  let maxDepth = 0;
  let errorCol = -1;
  let matchError = false;

  for (let i = 0; i < line.length; i++) {
    const char = line[i];

    if (char === '(' || char === '[' || char === '{' || char === '<') {
      stack.push({ char, col: i + 1 });
      maxDepth = Math.max(maxDepth, stack.length);
    } else if (char === ')' || char === ']' || char === '}' || char === '>') {
      if (stack.length === 0) {
        errorCol = i + 1;
        matchError = true;
        break;
      }

      const top = stack.pop();
      const expected =
        (top.char === '(' && char === ')') ||
        (top.char === '[' && char === ']') ||
        (top.char === '{' && char === '}') ||
        (top.char === '<' && char === '>');

      if (!expected) {
        errorCol = i + 1;
        matchError = true;
        break;
      }
    }
  }

  if (matchError) {
    console.log(`ERR ${errorCol}`);
  } else if (stack.length > 0) {
    const lastUnclosed = stack[stack.length - 1];
    console.log(`ERR ${lastUnclosed.col}`);
  } else {
    console.log(`OK ${maxDepth}`);
  }
});

rl.on('close', () => {
  process.exit(0);
});

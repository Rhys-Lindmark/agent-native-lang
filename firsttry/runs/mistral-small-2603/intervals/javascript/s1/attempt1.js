const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

let n = 0;
let intervals = [];
let lineCount = 0;

rl.on('line', (line) => {
  lineCount++;

  if (lineCount === 1) {
    n = parseInt(line.trim(), 10);
    if (isNaN(n) || n < 0 || n > 100000) {
      console.error('ERR');
      process.exit(0);
    }
    return;
  }

  if (lineCount > n + 1) {
    return;
  }

  const parts = line.trim().split(/\s+/);
  if (parts.length !== 2) {
    console.error('ERR');
    process.exit(0);
  }

  const a = parseInt(parts[0], 10);
  const b = parseInt(parts[1], 10);

  if (isNaN(a) || isNaN(b) || a > b) {
    console.error('ERR');
    process.exit(0);
  }

  intervals.push([a, b]);
});

rl.on('close', () => {
  if (n === 0) {
    process.exit(0);
  }

  if (lineCount - 1 < n) {
    console.error('ERR');
    process.exit(0);
  }

  intervals.sort((x, y) => x[0] - y[0]);

  const merged = [];
  let current = intervals[0];

  for (let i = 1; i < intervals.length; i++) {
    const next = intervals[i];
    if (current[1] >= next[0] - 1) {
      current[1] = Math.max(current[1], next[1]);
    } else {
      merged.push(current);
      current = next;
    }
  }
  merged.push(current);

  for (const interval of merged) {
    console.log(interval[0] + ' ' + interval[1]);
  }

  process.exit(0);
});

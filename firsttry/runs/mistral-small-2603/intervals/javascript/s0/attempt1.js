const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

let n = 0;
let intervals = [];

rl.on('line', (line) => {
  if (n === 0) {
    n = parseInt(line.trim(), 10);
    if (n === 0) {
      rl.close();
    }
  } else {
    const [a, b] = line.trim().split(/\s+/).map(Number);
    intervals.push([a, b]);
    if (intervals.length === n) {
      rl.close();
    }
  }
});

rl.on('close', () => {
  if (intervals.length === 0) {
    process.exit(0);
  }

  // Sort intervals by start value
  intervals.sort((x, y) => x[0] - y[0]);

  const merged = [];
  let current = intervals[0];

  for (let i = 1; i < intervals.length; i++) {
    const [a, b] = intervals[i];
    const [currA, currB] = current;

    if (a <= currB + 1) {
      // Merge intervals
      current = [currA, Math.max(currB, b)];
    } else {
      merged.push(current);
      current = [a, b];
    }
  }

  merged.push(current);

  // Output
  for (const [a, b] of merged) {
    console.log(`${a} ${b}`);
  }

  process.exit(0);
});

rl.on('error', (err) => {
  console.error('ERR');
  process.exit(0);
});

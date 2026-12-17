const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false
});

let numbers = [];
let lineNumber = 0;
let error = null;

rl.on('line', (line) => {
  lineNumber++;
  if (line === '') {
    return;
  }

  const trimmed = line.trim();
  if (trimmed === '') {
    return;
  }

  // Check if line matches the expected pattern
  if (!/^-?\d+$/.test(trimmed)) {
    error = lineNumber;
    rl.close();
    return;
  }

  const num = parseInt(trimmed, 10);
  if (num < -1000000000 || num > 1000000000) {
    error = lineNumber;
    rl.close();
    return;
  }

  numbers.push(num);
});

rl.on('close', () => {
  if (error !== null) {
    console.log(`ERR ${error}`);
    process.exit(0);
  }

  if (numbers.length === 0) {
    console.log('EMPTY');
    process.exit(0);
  }

  // Calculate statistics
  const sum = numbers.reduce((acc, val) => acc + val, 0);

  const sorted = [...numbers].sort((a, b) => a - b);
  const min = sorted[0];
  const max = sorted[sorted.length - 1];
  const medianIndex = Math.floor((sorted.length - 1) / 2);
  const median = sorted[medianIndex];

  // Calculate mean as a reduced fraction
  const totalSum = sum;
  const count = numbers.length;

  // Find gcd to reduce the fraction
  function gcd(a, b) {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b !== 0) {
      const temp = b;
      b = a % b;
      a = temp;
    }
    return a;
  }

  const commonDivisor = gcd(totalSum, count);
  const p = totalSum / commonDivisor;
  const q = count / commonDivisor;

  // Output results
  console.log(`sum ${sum}`);
  console.log(`min ${min} max ${max}`);
  console.log(`median ${median}`);
  console.log(`mean ${p}/${q}`);

  process.exit(0);
});

// Handle cases where input ends without newline
process.stdin.on('end', () => {
  // This is handled by the 'close' event above
});

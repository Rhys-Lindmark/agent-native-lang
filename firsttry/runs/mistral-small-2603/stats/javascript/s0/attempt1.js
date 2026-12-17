const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false
});

let numbers = [];
let lineCount = 0;
let firstInvalidLine = null;

function isValidNumber(str) {
  if (str === '') return false;
  let i = 0;
  if (str[i] === '-') {
    if (str.length === 1) return false;
    i++;
  }
  if (i >= str.length) return false;
  for (; i < str.length; i++) {
    if (str[i] < '0' || str[i] > '9') return false;
  }
  const num = parseInt(str, 10);
  return num >= -1000000000 && num <= 1000000000;
}

rl.on('line', (line) => {
  lineCount++;
  const trimmed = line.trimEnd();
  if (trimmed === '') {
    // Empty line, skip
    return;
  }
  if (!isValidNumber(trimmed)) {
    if (firstInvalidLine === null) {
      firstInvalidLine = lineCount;
    }
    return;
  }
  numbers.push(parseInt(trimmed, 10));
});

rl.on('close', () => {
  if (firstInvalidLine !== null) {
    console.log(`ERR ${firstInvalidLine}`);
    process.exit(0);
  }
  if (numbers.length === 0) {
    console.log('EMPTY');
    process.exit(0);
  }

  const sum = numbers.reduce((a, b) => a + b, 0);
  const min = Math.min(...numbers);
  const max = Math.max(...numbers);
  const sorted = [...numbers].sort((a, b) => a - b);
  const median = sorted[Math.floor((sorted.length - 1) / 2)];

  const gcd = (a, b) => {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b) {
      [a, b] = [b, a % b];
    }
    return a;
  };

  const total = sum;
  const num = total;
  let denom = numbers.length;
  const commonDivisor = gcd(num, denom);
  const p = num / commonDivisor;
  const q = denom / commonDivisor;

  console.log(`sum ${sum}`);
  console.log(`min ${min} max ${max}`);
  console.log(`median ${median}`);
  console.log(`mean ${p}/${q}`);
  process.exit(0);
});

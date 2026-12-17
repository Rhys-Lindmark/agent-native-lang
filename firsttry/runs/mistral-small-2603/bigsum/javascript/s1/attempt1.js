'use strict';

const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

let totalSum = 0n;
let maxPrefixSum = 0n;
let currentPrefixSum = 0n;

rl.on('line', (line) => {
  if (line.trim() === '') return;

  const num = BigInt(line.trim());
  totalSum += num;

  currentPrefixSum += num;
  if (currentPrefixSum > maxPrefixSum) {
    maxPrefixSum = currentPrefixSum;
  }
});

rl.on('close', () => {
  console.log(totalSum.toString());
  console.log(maxPrefixSum.toString());
  process.exit(0);
});

process.on('SIGINT', () => {
  rl.close();
  process.exit(0);
});

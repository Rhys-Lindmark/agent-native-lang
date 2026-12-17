'use strict';

const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    data = '';
  }

  // Split into lines. Handle trailing newline: if data ends with '\n', the
  // final empty string after split should not count as an extra line.
  let lines;
  if (data.length === 0) {
    lines = [];
  } else {
    lines = data.split('\n');
    if (lines[lines.length - 1] === '') {
      lines.pop();
    }
  }

  const valueRe = /^-?\d+$/;
  const nums = [];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line === '') continue;
    if (!valueRe.test(line)) {
      process.stdout.write('ERR ' + (i + 1) + '\n');
      return;
    }
    // Check range. Note: very long digit strings must be handled without
    // overflow issues; compare length first.
    const neg = line[0] === '-';
    const digits = neg ? line.slice(1) : line;
    // Strip leading zeros for length comparison
    const stripped = digits.replace(/^0+/, '');
    const LIMIT = '1000000000';
    let outOfRange = false;
    if (stripped.length > LIMIT.length) {
      outOfRange = true;
    } else if (stripped.length === LIMIT.length && stripped > LIMIT) {
      outOfRange = true;
    } else if (stripped.length === 0) {
      // all zeros -> value 0, fine
    }
    if (outOfRange) {
      process.stdout.write('ERR ' + (i + 1) + '\n');
      return;
    }
    const v = parseInt(line, 10);
    nums.push(v);
  }

  if (nums.length === 0) {
    process.stdout.write('EMPTY\n');
    return;
  }

  let sum = 0;
  let min = nums[0];
  let max = nums[0];
  for (const v of nums) {
    sum += v;
    if (v < min) min = v;
    if (v > max) max = v;
  }

  const sorted = nums.slice().sort((a, b) => a - b);
  const median = sorted[Math.floor((sorted.length - 1) / 2)];

  // Exact mean as reduced fraction: sum / count
  let p = sum;
  let q = nums.length;
  const g = gcd(Math.abs(p), q);
  p = p / g;
  q = q / g;

  process.stdout.write('sum ' + sum + '\n');
  process.stdout.write('min ' + min + ' max ' + max + '\n');
  process.stdout.write('median ' + median + '\n');
  process.stdout.write('mean ' + p + '/' + q + '\n');
}

function gcd(a, b) {
  while (b !== 0) {
    const t = a % b;
    a = b;
    b = t;
  }
  return a === 0 ? 1 : a;
}

main();
process.exit(0);

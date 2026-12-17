'use strict';

const fs = require('fs');

function gcd(a, b) {
  a = a < 0n ? -a : a;
  b = b < 0n ? -b : b;
  while (b) {
    const t = a % b;
    a = b;
    b = t;
  }
  return a;
}

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    data = '';
  }

  // Split into lines. If data is empty, there are no lines.
  // If data ends with '\n', the final empty string after split is not a line.
  let lines;
  if (data.length === 0) {
    lines = [];
  } else {
    lines = data.split('\n');
    if (lines.length > 0 && lines[lines.length - 1] === '' && data.endsWith('\n')) {
      lines.pop();
    }
  }

  const re = /^-?[0-9]+$/;
  const values = [];

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line === '') continue;
    if (!re.test(line)) {
      process.stdout.write('ERR ' + (i + 1) + '\n');
      return;
    }
    // Check range without relying on Number precision issues.
    // Strip leading zeros and sign for range check.
    let neg = false;
    let s = line;
    if (s[0] === '-') {
      neg = true;
      s = s.slice(1);
    }
    // Remove leading zeros
    let j = 0;
    while (j < s.length - 1 && s[j] === '0') j++;
    s = s.slice(j);
    // Compare with 1000000000 (10 digits)
    let outOfRange = false;
    if (s.length > 10) {
      outOfRange = true;
    } else if (s.length === 10) {
      if (s > '1000000000') outOfRange = true;
    }
    if (outOfRange) {
      process.stdout.write('ERR ' + (i + 1) + '\n');
      return;
    }
    const v = neg ? -Number(s) : Number(s);
    values.push(v);
  }

  if (values.length === 0) {
    process.stdout.write('EMPTY\n');
    return;
  }

  let sum = 0n;
  let min = values[0];
  let max = values[0];
  for (const v of values) {
    sum += BigInt(v);
    if (v < min) min = v;
    if (v > max) max = v;
  }

  const sorted = values.slice().sort((a, b) => a - b);
  const median = sorted[Math.floor((sorted.length - 1) / 2)];

  let p = sum;
  let q = BigInt(values.length);
  const g = gcd(p, q);
  p /= g;
  q /= g;
  if (q < 0n) { p = -p; q = -q; }

  const out = [];
  out.push('sum ' + sum.toString());
  out.push('min ' + min + ' max ' + max);
  out.push('median ' + median);
  out.push('mean ' + p.toString() + '/' + q.toString());
  process.stdout.write(out.join('\n') + '\n');
}

main();

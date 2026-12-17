'use strict';

const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  const tokens = data.split(/\s+/).filter(t => t.length > 0);
  if (tokens.length === 0) {
    return;
  }

  let idx = 0;
  const n = Number(tokens[idx++]);
  if (!Number.isInteger(n) || n < 0) {
    process.stdout.write('ERR\n');
    return;
  }

  if (n === 0) {
    return;
  }

  if (tokens.length < idx + 2 * n) {
    process.stdout.write('ERR\n');
    return;
  }

  const intervals = new Array(n);
  for (let i = 0; i < n; i++) {
    const a = Number(tokens[idx++]);
    const b = Number(tokens[idx++]);
    if (!Number.isInteger(a) || !Number.isInteger(b) || a > b) {
      process.stdout.write('ERR\n');
      return;
    }
    intervals[i] = [a, b];
  }

  intervals.sort((x, y) => (x[0] - y[0]) || (x[1] - y[1]));

  const out = [];
  let curStart = intervals[0][0];
  let curEnd = intervals[0][1];

  for (let i = 1; i < n; i++) {
    const [s, e] = intervals[i];
    // merge if overlapping or adjacent (s <= curEnd + 1)
    if (s <= curEnd + 1) {
      if (e > curEnd) curEnd = e;
    } else {
      out.push(curStart + ' ' + curEnd);
      curStart = s;
      curEnd = e;
    }
  }
  out.push(curStart + ' ' + curEnd);

  process.stdout.write(out.join('\n') + '\n');
}

try {
  main();
} catch (e) {
  process.stdout.write('ERR\n');
}
process.exitCode = 0;

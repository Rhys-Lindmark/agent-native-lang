const fs = require('fs');

function encode(s) {
  if (s.length === 0) return '';
  let result = '';
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    let count = 1;
    while (i + count < s.length && s[i + count] === ch) count++;
    result += count + ch;
    i += count;
  }
  return result;
}

function decode(s) {
  if (s.length === 0) return '';
  let result = '';
  let i = 0;
  while (i < s.length) {
    // parse count
    let j = i;
    while (j < s.length && s[j] >= '0' && s[j] <= '9') j++;
    if (j === i) return null; // no digits
    const countStr = s.slice(i, j);
    if (countStr[0] === '0') return null; // leading zero or zero
    if (j >= s.length) return null; // no letter
    const ch = s[j];
    if (!((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z'))) return null;
    const count = parseInt(countStr, 10);
    result += ch.repeat(count);
    i = j + 1;
  }
  return result;
}

const data = fs.readFileSync(0, 'utf8');
const lines = data.split('\n');
const out = [];
for (let line of lines) {
  if (line.endsWith('\r')) line = line.slice(0, -1);
  if (line.length === 0) continue;
  const cmd = line[0];
  const rest = line.length > 1 ? line.slice(2) : '';
  if (cmd === 'E') {
    out.push(encode(rest));
  } else if (cmd === 'D') {
    const decoded = decode(rest);
    out.push(decoded === null ? 'ERR' : decoded);
  }
}
process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));

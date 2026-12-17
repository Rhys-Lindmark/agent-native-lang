const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

const LIMIT = 1n << 64n; // 2^64

function validBase(s) {
  if (!/^[0-9]+$/.test(s)) return false;
  if (s.length > 1 && s[0] === '0') return false; // no leading zeros
  const v = parseInt(s, 10);
  return v >= 2 && v <= 36;
}

function digitValue(ch) {
  const c = ch.charCodeAt(0);
  if (c >= 48 && c <= 57) return c - 48;       // 0-9
  if (c >= 97 && c <= 122) return c - 97 + 10; // a-z
  if (c >= 65 && c <= 90) return c - 65 + 10;  // A-Z
  return -1;
}

function convertLine(line) {
  const tokens = line.split(' ');
  if (tokens.length !== 3) return 'ERR';
  const [fs, ts, ds] = tokens;
  if (!validBase(fs) || !validBase(ts)) return 'ERR';
  const F = parseInt(fs, 10);
  const T = parseInt(ts, 10);

  if (ds.length === 0) return 'ERR';
  let value = 0n;
  const base = BigInt(F);
  for (let i = 0; i < ds.length; i++) {
    const d = digitValue(ds[i]);
    if (d < 0 || d >= F) return 'ERR';
    value = value * base + BigInt(d);
  }

  if (value >= LIMIT) return 'OVERFLOW';

  if (value === 0n) return '0';

  const digits = '0123456789abcdefghijklmnopqrstuvwxyz';
  const tbase = BigInt(T);
  let out = '';
  let v = value;
  while (v > 0n) {
    const rem = Number(v % tbase);
    out = digits[rem] + out;
    v = v / tbase;
  }
  return out;
}

const outLines = [];
rl.on('line', (line) => {
  outLines.push(convertLine(line));
});

rl.on('close', () => {
  process.stdout.write(outLines.join('\n') + (outLines.length ? '\n' : ''));
  process.exit(0);
});

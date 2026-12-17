const fs = require('fs');

function isValidBase(str) {
  if (!/^[0-9]+$/.test(str)) return false;
  if (str.length > 1 && str[0] === '0') return false;
  const n = parseInt(str, 10);
  return n >= 2 && n <= 36;
}

function digitValue(ch) {
  const c = ch.charCodeAt(0);
  if (c >= 48 && c <= 57) return c - 48; // 0-9
  if (c >= 65 && c <= 90) return c - 65 + 10; // A-Z
  if (c >= 97 && c <= 122) return c - 97 + 10; // a-z
  return -1;
}

const LIMIT = 1n << 64n; // 2^64

function convertToBase(value, base) {
  if (value === 0n) return '0';
  const digits = '0123456789abcdefghijklmnopqrstuvwxyz';
  let result = '';
  const b = BigInt(base);
  while (value > 0n) {
    const rem = Number(value % b);
    result = digits[rem] + result;
    value /= b;
  }
  return result;
}

function processLine(line) {
  const tokens = line.split(' ');
  if (tokens.length !== 3) return 'ERR';
  const [fStr, tStr, dStr] = tokens;
  if (!isValidBase(fStr) || !isValidBase(tStr)) return 'ERR';
  const F = parseInt(fStr, 10);
  const T = parseInt(tStr, 10);
  if (dStr.length === 0) return 'ERR';

  // Validate digits and compute value
  let value = 0n;
  const bigF = BigInt(F);
  for (let i = 0; i < dStr.length; i++) {
    const dv = digitValue(dStr[i]);
    if (dv < 0 || dv >= F) return 'ERR';
    value = value * bigF + BigInt(dv);
    if (value >= LIMIT) {
      // Continue validating remaining digits before declaring overflow
      for (let j = i + 1; j < dStr.length; j++) {
        const dv2 = digitValue(dStr[j]);
        if (dv2 < 0 || dv2 >= F) return 'ERR';
      }
      return 'OVERFLOW';
    }
  }
  return convertToBase(value, T);
}

const input = fs.readFileSync(0, 'utf8');
const lines = input.split('\n');
const out = [];
for (const line of lines) {
  if (line === '' && lines[lines.length - 1] === line) continue; // skip trailing empty
  if (line === '') {
    out.push('ERR');
    continue;
  }
  out.push(processLine(line));
}
process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));

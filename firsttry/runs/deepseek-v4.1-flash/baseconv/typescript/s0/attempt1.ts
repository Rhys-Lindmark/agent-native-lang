import * as readline from 'node:readline';

const rl = readline.createInterface({ input: process.stdin });

function parseBase(s: string): number | null {
  if (!/^[0-9]+$/.test(s)) return null;
  if (s.length > 1 && s[0] === '0') return null;
  const n = parseInt(s, 10);
  if (!Number.isInteger(n) || n < 2 || n > 36) return null;
  return n;
}

function digitValue(c: string): number {
  const code = c.charCodeAt(0);
  if (code >= 48 && code <= 57) return code - 48;
  if (code >= 97 && code <= 122) return code - 97 + 10;
  if (code >= 65 && code <= 90) return code - 65 + 10;
  return -1;
}

const LIMIT = 1n << 64n;

function processLine(line: string): string {
  const tokens = line.split(' ');
  if (tokens.length !== 3) return 'ERR';
  const [fTok, tTok, dTok] = tokens;
  const F = parseBase(fTok);
  if (F === null) return 'ERR';
  const T = parseBase(tTok);
  if (T === null) return 'ERR';
  if (dTok.length === 0) return 'ERR';

  let value = 0n;
  const Fbig = BigInt(F);
  for (let i = 0; i < dTok.length; i++) {
    const dv = digitValue(dTok[i]);
    if (dv < 0 || dv >= F) return 'ERR';
    value = value * Fbig + BigInt(dv);
  }

  if (value >= LIMIT) return 'OVERFLOW';

  if (value === 0n) return '0';

  const digits = '0123456789abcdefghijklmnopqrstuvwxyz';
  const Tbig = BigInt(T);
  let out = '';
  let v = value;
  while (v > 0n) {
    const r = Number(v % Tbig);
    out = digits[r] + out;
    v = v / Tbig;
  }
  return out;
}

rl.on('line', (line: string) => {
  process.stdout.write(processLine(line) + '\n');
});

rl.on('close', () => {
  process.exit(0);
});

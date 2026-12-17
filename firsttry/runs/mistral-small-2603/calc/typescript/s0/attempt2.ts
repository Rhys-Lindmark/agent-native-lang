// @ts-check
import { createInterface } from 'node:readline';

const rl = createInterface({
  input: process.stdin,
  output: process.stdout,
});

const tokens = (line: string) => {
  const re = /\s*([()+\-*/%]|[0-9]+)\s*/g;
  const out: string[] = [];
  let m: RegExpExecArray | null;
  while ((m = re.exec(line)) !== null) {
    out.push(m[1]);
  }
  if (re.lastIndex !== line.length) return null;
  return out;
};

const parse = (toks: string[]): { val: bigint, rest: number } | null => {
  const parseExpr = (toks: string[]): { val: bigint, rest: number } | null => {
    let p = parseTerm(toks);
    if (p === null) return null;
    while (p.rest < toks.length) {
      const op = toks[p.rest];
      if (op !== '+' && op !== '-') break;
      const q = parseTerm(toks.slice(p.rest + 1));
      if (q === null) return null;
      const b = q.val;
      p.val = op === '+' ? p.val + b : p.val - b;
      p.rest += q.rest + 1;
    }
    return p;
  };

  const parseTerm = (toks: string[]): { val: bigint, rest: number } | null => {
    let p = parseUnary(toks);
    if (p === null) return null;
    while (p.rest < toks.length) {
      const op = toks[p.rest];
      if (op !== '*' && op !== '/' && op !== '%') break;
      const q = parseUnary(toks.slice(p.rest + 1));
      if (q === null) return null;
      const b = q.val;
      if ((op === '/' || op === '%') && b === 0n) return null;
      let v: bigint;
      if (op === '*') {
        v = p.val * b;
      } else if (op === '/') {
        v = p.val / b;
      } else { // '%'
        v = p.val % b;
      }
      p.val = v;
      p.rest += q.rest + 1;
    }
    return p;
  };

  const parseUnary = (toks: string[]): { val: bigint, rest: number } | null => {
    if (toks.length === 0) return null;
    if (toks[0] === '-') {
      const p = parseUnary(toks.slice(1));
      if (p === null) return null;
      return { val: -p.val, rest: p.rest + 1 };
    }
    return parseAtom(toks);
  };

  const parseAtom = (toks: string[]): { val: bigint, rest: number } | null => {
    if (toks.length === 0) return null;
    if (toks[0] === '(') {
      const p = parseExpr(toks.slice(1));
      if (p === null) return null;
      if (p.rest >= toks.length || toks[p.rest] !== ')') return null;
      return { val: p.val, rest: p.rest + 1 };
    }
    const num = toks[0];
    if (!/^[0-9]+$/.test(num)) return null;
    return { val: BigInt(num), rest: 1 };
  };

  return parseExpr(toks);
};

rl.on('line', (line) => {
  const trimmed = line.trim();
  if (trimmed === '') {
    return;
  }
  const toks = tokens(trimmed);
  if (toks === null) {
    console.log('ERR parse');
    return;
  }
  const p = parse(toks);
  if (p === null || p.rest !== toks.length) {
    console.log('ERR parse');
    return;
  }
  console.log(p.val.toString());
});

rl.on('close', () => process.exit(0));

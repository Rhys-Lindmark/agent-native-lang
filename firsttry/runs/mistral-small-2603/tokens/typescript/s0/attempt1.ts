/// <reference types="node" />

import { stdin, stdout } from 'node:process';

type Token = { kind: string; text: string; pos: number };
type Result = Token[] | { err: number };

function tokenizeLine(line: string): Result {
  const tokens: Token[] = [];
  let i = 0;
  const n = line.length;

  const skipWs = () => {
    while (i < n && (line[i] === ' ' || line[i] === '\t')) i++;
  };

  const isIdStart = (c: string) => /[A-Za-z_]/.test(c);
  const isIdCont = (c: string) => /[A-Za-z0-9_]/.test(c);
  const isDigit = (c: string) => /[0-9]/.test(c);
  const isOpChar = (c: string) => /[+\-*/<>=!(){};]/.test(c);

  while (i < n) {
    skipWs();
    if (i >= n) break;

    const start = i + 1; // 1-based
    const c = line[i];

    // ID
    if (isIdStart(c)) {
      let j = i + 1;
      while (j < n && isIdCont(line[j])) j++;
      tokens.push({ kind: 'ID', text: line.slice(i, j), pos: start });
      i = j;
      continue;
    }

    // INT
    if (isDigit(c)) {
      let j = i + 1;
      while (j < n && isDigit(line[j])) j++;
      if (j < n && isIdStart(line[j])) {
        return { err: start };
      }
      tokens.push({ kind: 'INT', text: line.slice(i, j), pos: start });
      i = j;
      continue;
    }

    // STR
    if (c === '"') {
      let j = i + 1;
      let valid = true;
      while (j < n && line[j] !== '"') {
        if (line[j] === '\\') {
          if (j + 1 >= n) {
            valid = false;
            break;
          }
          const esc = line[j + 1];
          if (!('"\\nt'.includes(esc))) {
            valid = false;
            break;
          }
          j += 2;
        } else {
          j += 1;
        }
      }
      if (j >= n || !valid) {
        return { err: start };
      }
      tokens.push({ kind: 'STR', text: line.slice(i, j + 1), pos: start });
      i = j + 1;
      continue;
    }

    // OP
    if (isOpChar(c)) {
      // Longest match first
      const ops = ['==', '!=', '<=', '>=', '&&', '||'];
      let matched = '';
      for (const op of ops) {
        if (line.slice(i, i + op.length) === op) {
          matched = op;
          break;
        }
      }
      if (matched) {
        tokens.push({ kind: 'OP', text: matched, pos: start });
        i += matched.length;
        continue;
      }
      tokens.push({ kind: 'OP', text: c, pos: start });
      i += 1;
      continue;
    }

    // Error
    return { err: start };
  }

  return tokens;
}

function formatResult(res: Result): string {
  if ('err' in res) {
    return `ERR ${res.err}`;
  }
  return res.map(t => `${t.kind}:${t.text}`).join(' ');
}

function processLines() {
  let buf = '';
  stdin.setEncoding('utf8');
  stdin.on('data', (chunk) => {
    buf += chunk;
  });
  stdin.on('end', () => {
    const lines = buf.split(/\r?\n/);
    for (const line of lines) {
      if (line.trim() === '') continue;
      const res = tokenizeLine(line);
      stdout.write(formatResult(res) + '\n');
    }
    stdout.end();
  });
}

processLines();

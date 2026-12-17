'use strict';

const fs = require('fs');

function tokenizeLine(line) {
  const tokens = [];
  let i = 0;
  const n = line.length;

  const isLetter = (c) => (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
  const isDigit = (c) => c >= '0' && c <= '9';
  const isIdStart = (c) => isLetter(c) || c === '_';
  const isIdPart = (c) => isLetter(c) || isDigit(c) || c === '_';

  while (i < n) {
    const c = line[i];

    // skip spaces and tabs
    if (c === ' ' || c === '\t') {
      i++;
      continue;
    }

    // ID
    if (isIdStart(c)) {
      const start = i;
      i++;
      while (i < n && isIdPart(line[i])) i++;
      tokens.push('ID:' + line.slice(start, i));
      continue;
    }

    // INT
    if (isDigit(c)) {
      const start = i;
      i++;
      while (i < n && isDigit(line[i])) i++;
      // check next char
      if (i < n && (isLetter(line[i]) || line[i] === '_')) {
        return { error: start + 1 };
      }
      tokens.push('INT:' + line.slice(start, i));
      continue;
    }

    // STR
    if (c === '"') {
      const start = i;
      i++;
      let ok = false;
      while (i < n) {
        const ch = line[i];
        if (ch === '\\') {
          if (i + 1 >= n) {
            // backslash at end without escape char
            return { error: i + 1 };
          }
          const esc = line[i + 1];
          if (esc === '"' || esc === '\\' || esc === 'n' || esc === 't') {
            i += 2;
          } else {
            return { error: i + 1 };
          }
        } else if (ch === '"') {
          i++;
          ok = true;
          break;
        } else {
          i++;
        }
      }
      if (!ok) {
        return { error: start + 1 };
      }
      tokens.push('STR:' + line.slice(start, i));
      continue;
    }

    // OP
    const two = line.slice(i, i + 2);
    if (two === '==' || two === '!=' || two === '<=' || two === '>=' || two === '&&' || two === '||') {
      tokens.push('OP:' + two);
      i += 2;
      continue;
    }
    if ('+-*/<>=!(){};'.includes(c)) {
      tokens.push('OP:' + c);
      i++;
      continue;
    }

    // error
    return { error: i + 1 };
  }

  return { tokens };
}

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split('\n');
  const out = [];

  for (let raw of lines) {
    // remove trailing \r if present
    if (raw.endsWith('\r')) raw = raw.slice(0, -1);
    // skip empty or whitespace-only lines (spaces and tabs)
    let onlyWs = true;
    for (const ch of raw) {
      if (ch !== ' ' && ch !== '\t') {
        onlyWs = false;
        break;
      }
    }
    if (onlyWs) continue;

    const res = tokenizeLine(raw);
    if (res.error !== undefined) {
      out.push('ERR ' + res.error);
    } else {
      out.push(res.tokens.join(' '));
    }
  }

  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

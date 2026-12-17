'use strict';

const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

function tokenizeLine(line) {
  // Skip empty lines or lines with only spaces and tabs
  if (/^[ \t]*$/.test(line)) {
    return null; // signal to skip
  }

  const tokens = [];
  let i = 0;
  const len = line.length;

  while (i < len) {
    // Skip spaces and tabs
    if (line[i] === ' ' || line[i] === '\t') {
      i++;
      continue;
    }

    const ch = line[i];
    const col = i + 1; // 1-based column

    // Check for ID: starts with letter or _
    if ((ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z') || ch === '_') {
      let j = i + 1;
      while (j < len) {
        const c = line[j];
        if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c === '_') {
          j++;
        } else {
          break;
        }
      }
      tokens.push('ID:' + line.slice(i, j));
      i = j;
      continue;
    }

    // Check for INT: starts with digit
    if (ch >= '0' && ch <= '9') {
      let j = i + 1;
      while (j < len && line[j] >= '0' && line[j] <= '9') {
        j++;
      }
      // If immediately followed by a letter or _, that's an error at the first digit's column
      if (j < len) {
        const nextCh = line[j];
        if ((nextCh >= 'A' && nextCh <= 'Z') || (nextCh >= 'a' && nextCh <= 'z') || nextCh === '_') {
          return 'ERR ' + col;
        }
      }
      tokens.push('INT:' + line.slice(i, j));
      i = j;
      continue;
    }

    // Check for STR: starts with "
    if (ch === '"') {
      let j = i + 1;
      let closed = false;
      while (j < len) {
        const c = line[j];
        if (c === '\\') {
          // Backslash escape
          if (j + 1 >= len) {
            // Backslash at end of line - no valid escape follows
            return 'ERR ' + (j + 1); // column of backslash
          }
          const esc = line[j + 1];
          if (esc === '"' || esc === '\\' || esc === 'n' || esc === 't') {
            j += 2;
          } else {
            // Invalid escape character after backslash
            return 'ERR ' + (j + 1); // column of backslash
          }
        } else if (c === '"') {
          closed = true;
          j++;
          break;
        } else {
          j++;
        }
      }
      if (!closed) {
        // Missing closing quote - error at opening quote's column
        return 'ERR ' + col;
      }
      tokens.push('STR:' + line.slice(i, j));
      i = j;
      continue;
    }

    // Check for OP operators
    // Two-character operators first (longest match)
    if (i + 1 < len) {
      const twoChar = line.slice(i, i + 2);
      if (twoChar === '==' || twoChar === '!=' || twoChar === '<=' || twoChar === '>=' || twoChar === '&&' || twoChar === '||') {
        tokens.push('OP:' + twoChar);
        i += 2;
        continue;
      }
    }

    // Single character operators
    if ('+-*/<>=!(){};'.includes(ch)) {
      tokens.push('OP:' + ch);
      i++;
      continue;
    }

    // Any other character is an error
    return 'ERR ' + col;
  }

  return tokens.join(' ');
}

rl.on('line', (line) => {
  const result = tokenizeLine(line);
  if (result !== null) {
    console.log(result);
  }
});

rl.on('close', () => {
  process.exit(0);
});

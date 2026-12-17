const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

const lines = [];

rl.on('line', (line) => {
  lines.push(line);
});

rl.on('close', () => {
  const output = [];
  for (const line of lines) {
    output.push(tokenizeLine(line));
  }
  process.stdout.write(output.join('\n') + (output.length ? '\n' : ''));
});

function tokenizeLine(line) {
  // skip lines that are empty or contain only spaces and tabs
  if (/^[ \t]*$/.test(line)) {
    return null;
  }

  const tokens = [];
  let i = 0;
  const n = line.length;

  while (i < n) {
    const c = line[i];

    // skip spaces and tabs
    if (c === ' ' || c === '\t') {
      i++;
      continue;
    }

    // ID
    if (/[A-Za-z_]/.test(c)) {
      let j = i + 1;
      while (j < n && /[A-Za-z0-9_]/.test(line[j])) j++;
      tokens.push('ID:' + line.slice(i, j));
      i = j;
      continue;
    }

    // INT
    if (/[0-9]/.test(c)) {
      let j = i;
      while (j < n && /[0-9]/.test(line[j])) j++;
      // If immediately followed by an ASCII letter or '_', error at first digit's column
      if (j < n && /[A-Za-z_]/.test(line[j])) {
        return 'ERR ' + (i + 1);
      }
      tokens.push('INT:' + line.slice(i, j));
      i = j;
      continue;
    }

    // STR
    if (c === '"') {
      const start = i;
      let j = i + 1;
      let ok = false;
      while (j < n) {
        const ch = line[j];
        if (ch === '\\') {
          if (j + 1 >= n) {
            // backslash at end - missing closing quote? Actually backslash must be followed by one of " \ n t
            // If no next char, it's not a valid escape -> error at backslash column
            return 'ERR ' + (j + 1);
          }
          const next = line[j + 1];
          if (next === '"' || next === '\\' || next === 'n' || next === 't') {
            j += 2;
            continue;
          } else {
            // invalid escape -> error at backslash column
            return 'ERR ' + (j + 1);
          }
        } else if (ch === '"') {
          j++;
          ok = true;
          break;
        } else {
          j++;
        }
      }
      if (!ok) {
        // missing closing quote -> error at opening quote's column
        return 'ERR ' + (start + 1);
      }
      tokens.push('STR:' + line.slice(start, j));
      i = j;
      continue;
    }

    // OP: longest match among == != <= >= && || and single chars + - * / < > = ! ( ) { } ;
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

    // Any other character is an error at its column
    return 'ERR ' + (i + 1);
  }

  return tokens.join(' ');
}

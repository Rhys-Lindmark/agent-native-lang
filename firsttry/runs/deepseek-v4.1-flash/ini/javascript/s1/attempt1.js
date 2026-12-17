const fs = require('fs');

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split('\n');
  // If input ends with newline, split produces a trailing empty string.
  // That trailing empty line is not a real line in the file; but an empty line
  // in the middle is. We need to be careful: the task says "counting every input line".
  // A trailing newline does not create an extra line. So if the last element is '' and
  // the original input ended with '\n', drop it.
  if (lines.length > 0 && lines[lines.length - 1] === '' && input.endsWith('\n')) {
    lines.pop();
  }

  const nameRe = /^[A-Za-z0-9_.-]+$/;

  const sections = new Map(); // name -> Map(key -> value)
  let currentSection = null;
  let inQueries = false;
  let errorLine = -1;

  // We'll process line by line. Once we hit '---', everything after is queries.
  // But if config is invalid, we print ERR and stop entirely (even if queries follow).
  // So we must fully validate config first, then process queries.

  let queryStart = -1;
  for (let i = 0; i < lines.length; i++) {
    const raw = lines[i];
    if (raw === '---') {
      queryStart = i + 1;
      break;
    }
  }

  // Determine config lines: either all lines, or up to '---'
  const configEnd = queryStart === -1 ? lines.length : queryStart - 1;

  for (let i = 0; i < configEnd; i++) {
    const raw = lines[i];
    const lineNo = i + 1;
    const trimmed = raw.trim();
    if (trimmed === '') continue;
    // comment: after leading whitespace, first char is ; or #
    // leading whitespace removed by trimStart, but we need to check original leading ws
    const leadTrimmed = raw.replace(/^[ \t]+/, '');
    if (leadTrimmed.length > 0 && (leadTrimmed[0] === ';' || leadTrimmed[0] === '#')) {
      continue;
    }
    // section header
    if (trimmed.startsWith('[') && trimmed.endsWith(']')) {
      const name = trimmed.slice(1, -1).trim();
      if (!nameRe.test(name)) {
        errorLine = lineNo;
        break;
      }
      if (!sections.has(name)) sections.set(name, new Map());
      currentSection = sections.get(name);
      continue;
    }
    // entry
    const eq = trimmed.indexOf('=');
    if (eq === -1) {
      errorLine = lineNo;
      break;
    }
    const key = trimmed.slice(0, eq).trim();
    const value = trimmed.slice(eq + 1).trim();
    if (!nameRe.test(key)) {
      errorLine = lineNo;
      break;
    }
    if (currentSection === null) {
      errorLine = lineNo;
      break;
    }
    currentSection.set(key, value);
  }

  if (errorLine !== -1) {
    process.stdout.write('ERR ' + errorLine + '\n');
    return;
  }

  if (queryStart === -1) {
    return;
  }

  const out = [];
  for (let i = queryStart; i < lines.length; i++) {
    const q = lines[i];
    if (q === '') continue; // allow blank query lines? Task says query lines well-formed; skip empties.
    const parts = q.split(' ');
    if (parts[0] === 'GET') {
      const sec = parts[1];
      const key = parts[2];
      const s = sections.get(sec);
      if (!s || !s.has(key)) {
        out.push('MISSING');
      } else {
        out.push(s.get(key));
      }
    } else if (parts[0] === 'KEYS') {
      const sec = parts[1];
      const s = sections.get(sec);
      if (!s) {
        out.push('MISSING');
      } else if (s.size === 0) {
        out.push('(none)');
      } else {
        const keys = Array.from(s.keys()).sort((a, b) => {
          // byte value sort
          if (a < b) return -1;
          if (a > b) return 1;
          return 0;
        });
        out.push(keys.join(' '));
      }
    }
  }
  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

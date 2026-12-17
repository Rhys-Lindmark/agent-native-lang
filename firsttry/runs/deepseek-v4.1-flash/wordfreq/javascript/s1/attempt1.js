const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    data = '';
  }

  // Find end of first line
  let nl = data.indexOf('\n');
  let firstLine, rest;
  if (nl === -1) {
    firstLine = data;
    rest = '';
  } else {
    firstLine = data.slice(0, nl);
    rest = data.slice(nl + 1);
  }

  // Parse k
  const kTrim = firstLine.trim();
  let k = 0;
  if (kTrim !== '' && /^[0-9]+$/.test(kTrim)) {
    k = parseInt(kTrim, 10);
    if (!isFinite(k) || k < 0) k = 0;
    if (k > 1000) k = 1000;
  } else if (kTrim !== '') {
    // invalid k
    process.stdout.write('ERR\n');
    process.exit(0);
  }

  if (k === 0) {
    process.exit(0);
  }

  // Tokenize
  const counts = new Map();
  let word = '';
  const len = rest.length;
  for (let i = 0; i < len; i++) {
    const c = rest.charCodeAt(i);
    let isWordChar = false;
    let ch = rest[i];
    if (c >= 97 && c <= 122) { // a-z
      isWordChar = true;
    } else if (c >= 65 && c <= 90) { // A-Z
      isWordChar = true;
      ch = String.fromCharCode(c + 32);
    } else if (c >= 48 && c <= 57) { // 0-9
      isWordChar = true;
    }
    if (isWordChar) {
      word += ch;
    } else {
      if (word.length > 0) {
        counts.set(word, (counts.get(word) || 0) + 1);
        word = '';
      }
    }
  }
  if (word.length > 0) {
    counts.set(word, (counts.get(word) || 0) + 1);
  }

  const entries = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    // byte order comparison
    const wa = a[0], wb = b[0];
    const n = Math.min(wa.length, wb.length);
    for (let i = 0; i < n; i++) {
      const ca = wa.charCodeAt(i);
      const cb = wb.charCodeAt(i);
      if (ca !== cb) return ca - cb;
    }
    return wa.length - wb.length;
  });

  const limit = Math.min(k, entries.length);
  let out = '';
  for (let i = 0; i < limit; i++) {
    out += entries[i][0] + ' ' + entries[i][1] + '\n';
  }
  process.stdout.write(out);
}

main();
process.exit(0);

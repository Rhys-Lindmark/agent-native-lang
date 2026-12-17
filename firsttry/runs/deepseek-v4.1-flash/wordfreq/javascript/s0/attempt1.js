const fs = require('fs');

function main() {
  let data;
  try {
    data = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  // Split first line
  let idx = data.indexOf('\n');
  let firstLine, rest;
  if (idx === -1) {
    firstLine = data;
    rest = '';
  } else {
    firstLine = data.slice(0, idx);
    rest = data.slice(idx + 1);
  }

  // Trim possible \r
  firstLine = firstLine.replace(/\r$/, '');

  const k = Number(firstLine.trim());
  if (!Number.isInteger(k) || k < 0 || k > 1000 || firstLine.trim() === '' || !/^\d+$/.test(firstLine.trim())) {
    process.stdout.write('ERR\n');
    return;
  }

  // Build lowercase text and extract words
  const counts = new Map();
  const len = rest.length;
  let i = 0;
  while (i < len) {
    const c = rest.charCodeAt(i);
    // check if word char: [a-z0-9] after lowercasing A-Z
    let isWord = false;
    let ch = rest[i];
    let lower = ch;
    if (c >= 65 && c <= 90) { // A-Z
      lower = String.fromCharCode(c + 32);
      isWord = true;
    } else if (c >= 97 && c <= 122) { // a-z
      isWord = true;
    } else if (c >= 48 && c <= 57) { // 0-9
      isWord = true;
    }
    if (isWord) {
      let start = i;
      i++;
      while (i < len) {
        const cc = rest.charCodeAt(i);
        if ((cc >= 65 && cc <= 90) || (cc >= 97 && cc <= 122) || (cc >= 48 && cc <= 57)) {
          i++;
        } else {
          break;
        }
      }
      let word = rest.slice(start, i).toLowerCase();
      counts.set(word, (counts.get(word) || 0) + 1);
    } else {
      i++;
    }
  }

  const entries = Array.from(counts.entries());
  entries.sort((a, b) => {
    if (b[1] !== a[1]) return b[1] - a[1];
    return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0;
  });

  const limit = Math.min(k, entries.length);
  let out = '';
  for (let j = 0; j < limit; j++) {
    out += entries[j][0] + ' ' + entries[j][1] + '\n';
  }
  process.stdout.write(out);
}

try {
  main();
} catch (e) {
  try { process.stdout.write('ERR\n'); } catch (_) {}
}
process.exit(0);

const fs = require('fs');

function parseCSV(text) {
  const records = [];
  let fields = [];
  let field = '';
  let inQuotes = false;
  let quoted = false;
  let fieldStart = true;
  let i = 0;
  const n = text.length;

  while (i < n) {
    const c = text[i];
    if (inQuotes) {
      if (c === '"') {
        if (i + 1 < n && text[i + 1] === '"') {
          field += '"';
          i += 2;
          continue;
        } else {
          inQuotes = false;
          i++;
          // closing quote must be followed by comma, newline, or EOF (or \r\n)
          if (i < n) {
            const next = text[i];
            if (next === ',') {
              // ok
            } else if (next === '\n') {
              // ok
            } else if (next === '\r' && i + 1 < n && text[i + 1] === '\n') {
              // ok
            } else {
              return null;
            }
          }
          continue;
        }
      } else {
        field += c;
        i++;
        continue;
      }
    } else {
      if (c === '"') {
        if (!fieldStart) return null;
        inQuotes = true;
        quoted = true;
        fieldStart = false;
        i++;
        continue;
      } else if (c === ',') {
        fields.push(field);
        field = '';
        fieldStart = true;
        i++;
        continue;
      } else if (c === '\n') {
        fields.push(field);
        records.push(fields);
        fields = [];
        field = '';
        fieldStart = true;
        i++;
        continue;
      } else if (c === '\r' && i + 1 < n && text[i + 1] === '\n') {
        fields.push(field);
        records.push(fields);
        fields = [];
        field = '';
        fieldStart = true;
        i += 2;
        continue;
      } else {
        field += c;
        fieldStart = false;
        i++;
        continue;
      }
    }
  }

  if (inQuotes) return null;

  // last field
  if (field !== '' || fields.length > 0 || fieldStart === false) {
    fields.push(field);
  }
  if (fields.length > 0 || (n > 0 && text[n - 1] !== '\n')) {
    if (fields.length > 0) {
      records.push(fields);
    }
  }

  // Remove records that are a single empty field (empty lines)
  const filtered = [];
  for (const rec of records) {
    if (rec.length === 1 && rec[0] === '') continue;
    filtered.push(rec);
  }
  return filtered;
}

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  // First line: G V
  let firstNewline = input.indexOf('\n');
  let headerLine, rest;
  if (firstNewline === -1) {
    headerLine = input;
    rest = '';
  } else {
    headerLine = input.slice(0, firstNewline);
    rest = input.slice(firstNewline + 1);
  }

  // Remove trailing \r from headerLine
  if (headerLine.endsWith('\r')) headerLine = headerLine.slice(0, -1);

  const headerParts = headerLine.split(' ');
  if (headerParts.length !== 2) {
    process.stdout.write('ERR\n');
    return;
  }
  const G = headerParts[0];
  const V = headerParts[1];
  if (G === '' || V === '') {
    process.stdout.write('ERR\n');
    return;
  }

  const records = parseCSV(rest);
  if (records === null) {
    process.stdout.write('ERR\n');
    return;
  }

  if (records.length === 0) {
    process.stdout.write('ERR\n');
    return;
  }

  const header = records[0];
  // header names distinct
  const seen = new Set();
  for (const h of header) {
    if (seen.has(h)) {
      process.stdout.write('ERR\n');
      return;
    }
    seen.add(h);
  }
  const gi = header.indexOf(G);
  const vi = header.indexOf(V);
  if (gi === -1 || vi === -1) {
    process.stdout.write('ERR\n');
    return;
  }

  const sums = new Map();
  const ncol = header.length;

  for (let r = 1; r < records.length; r++) {
    const rec = records[r];
    if (rec.length !== ncol) {
      process.stdout.write('ERR\n');
      return;
    }
    const valStr = rec[vi];
    if (!/^-?\d+$/.test(valStr)) {
      process.stdout.write('ERR\n');
      return;
    }
    const val = parseInt(valStr, 10);
    const key = rec[gi];
    if (sums.has(key)) {
      sums.set(key, sums.get(key) + val);
    } else {
      sums.set(key, val);
    }
  }

  if (sums.size === 0) {
    return;
  }

  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    const ba = Buffer.from(a, 'utf8');
    const bb = Buffer.from(b, 'utf8');
    return Buffer.compare(ba, bb);
  });

  const outLines = [];
  for (const k of keys) {
    outLines.push(k + '\t' + sums.get(k));
  }
  process.stdout.write(outLines.join('\n') + '\n');
}

main();

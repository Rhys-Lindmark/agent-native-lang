const fs = require('fs');

function fail() {
  console.log('ERR');
  process.exit(0);
}

function parseCSV(text) {
  const records = [];
  let i = 0;
  const n = text.length;
  let currentRecord = [];
  let currentField = '';
  let inQuotes = false;
  let fieldStart = true;
  let recordStart = true;

  while (i < n) {
    const c = text[i];

    if (inQuotes) {
      if (c === '"') {
        if (i + 1 < n && text[i + 1] === '"') {
          currentField += '"';
          i += 2;
          continue;
        } else {
          inQuotes = false;
          i++;
          // closing quote must be followed by comma, newline, or EOF
          if (i < n && text[i] !== ',' && text[i] !== '\n') {
            return null;
          }
          continue;
        }
      } else {
        currentField += c;
        i++;
        continue;
      }
    }

    if (c === '"') {
      if (currentField.length > 0) {
        return null;
      }
      if (!fieldStart) {
        return null;
      }
      inQuotes = true;
      fieldStart = false;
      i++;
      continue;
    }

    if (c === ',') {
      currentRecord.push(currentField);
      currentField = '';
      fieldStart = true;
      i++;
      continue;
    }

    if (c === '\n') {
      currentRecord.push(currentField);
      currentField = '';
      if (!(currentRecord.length === 1 && currentRecord[0] === '')) {
        records.push(currentRecord);
      }
      currentRecord = [];
      fieldStart = true;
      recordStart = true;
      i++;
      continue;
    }

    currentField += c;
    fieldStart = false;
    recordStart = false;
    i++;
  }

  if (inQuotes) return null;

  if (i === n && (currentField.length > 0 || currentRecord.length > 0 || !recordStart)) {
    currentRecord.push(currentField);
    if (!(currentRecord.length === 1 && currentRecord[0] === '')) {
      records.push(currentRecord);
    }
  }

  return records;
}

function main() {
  let input = '';
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    fail();
  }

  if (input.length === 0) {
    fail();
  }

  const firstNewline = input.indexOf('\n');
  let firstLine, rest;
  if (firstNewline === -1) {
    firstLine = input;
    rest = '';
  } else {
    firstLine = input.slice(0, firstNewline);
    rest = input.slice(firstNewline + 1);
  }

  const headerParts = firstLine.split(' ');
  if (headerParts.length !== 2) fail();
  const [G, V] = headerParts;
  if (!G || !V) fail();

  if (rest.length === 0) {
    // no data records
    return;
  }

  const records = parseCSV(rest);
  if (records === null) fail();

  if (records.length === 0) {
    return;
  }

  const header = records[0];
  if (!header) fail();

  const seen = new Set();
  for (const h of header) {
    if (seen.has(h)) fail();
    seen.add(h);
  }

  const gIdx = header.indexOf(G);
  const vIdx = header.indexOf(V);
  if (gIdx === -1 || vIdx === -1) fail();

  const sums = new Map();

  for (let r = 1; r < records.length; r++) {
    const rec = records[r];
    if (rec.length !== header.length) fail();
    const vField = rec[vIdx];
    if (!/^-?\d+$/.test(vField)) fail();
    const num = parseInt(vField, 10);
    const gVal = rec[gIdx];
    sums.set(gVal, (sums.get(gVal) || 0) + num);
  }

  if (sums.size === 0) return;

  const keys = Array.from(sums.keys()).sort((a, b) => {
    const ba = Buffer.from(a, 'utf8');
    const bb = Buffer.from(b, 'utf8');
    return Buffer.compare(ba, bb);
  });

  let out = '';
  for (const k of keys) {
    out += k + '\t' + sums.get(k) + '\n';
  }
  process.stdout.write(out);
}

main();

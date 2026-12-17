'use strict';

const fs = require('fs');

function main() {
  // Read all stdin
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    console.log('ERR');
    process.exit(0);
  }

  if (input.length === 0) {
    console.log('ERR');
    process.exit(0);
  }

  // First line: G V
  const firstNewline = input.indexOf('\n');
  let firstLine, rest;
  if (firstNewline === -1) {
    firstLine = input;
    rest = '';
  } else {
    firstLine = input.slice(0, firstNewline);
    rest = input.slice(firstNewline + 1);
  }

  // Parse first line: must be exactly "G V" with one space separating two non-empty tokens
  // The task says: "the names of the group column and the value column, separated by one space"
  // So we split by space. But what if there are extra spaces? The spec says "separated by one space".
  // Let's assume exactly one space between G and V, and no leading/trailing spaces unless specified.
  // Actually, let's be careful: the example shows "city amount" - just two words separated by a space.
  // We'll split on whitespace but validate that there are exactly two parts.
  
  const parts = firstLine.split(/\s+/).filter(p => p.length > 0);
  if (parts.length !== 2) {
    console.log('ERR');
    process.exit(0);
  }
  const groupName = parts[0];
  const valueName = parts[1];

  // Now parse the CSV from `rest`
  // We need to parse records properly handling quoted fields
  
  // First, check if rest is empty or only whitespace/newlines after trimming? 
  // The spec says: "The rest of stdin is CSV text"
  // Records end with newline; last record may lack it.
  // A record that is a single empty field (an empty line) is skipped.
  
  // Let's parse the CSV into records (arrays of fields)
  const records = [];
  let i = 0;
  const len = rest.length;
  
  while (i < len) {
    // Start parsing a new record
    const fields = [];
    let currentField = '';
    let inQuotes = false;
    let fieldStart = true; // whether we're at the start of a field
    let recordEnded = false;
    
    while (i < len && !recordEnded) {
      const ch = rest[i];
      
      if (inQuotes) {
        if (ch === '"') {
          // Check if next char is also a quote (escaped quote)
          if (i + 1 < len && rest[i + 1] === '"') {
            currentField += '"';
            i += 2;
          } else {
            // Closing quote
            inQuotes = false;
            i++;
            // After closing quote, we expect comma, newline, or end of input
            // If not, it's invalid
            if (i < len) {
              const nextCh = rest[i];
              if (nextCh !== ',' && nextCh !== '\n') {
                console.log('ERR');
                process.exit(0);
              }
            }
          }
        } else {
          currentField += ch;
          i++;
        }
      } else {
        if (ch === '"') {
          // Quote inside unquoted field is invalid
          // Also, a quoted field must start at the beginning of the field
          if (!fieldStart) {
            console.log('ERR');
            process.exit(0);
          }
          inQuotes = true;
          fieldStart = false;
          i++;
        } else if (ch === ',') {
          fields.push(currentField);
          currentField = '';
          fieldStart = true;
          i++;
        } else if (ch === '\n') {
          fields.push(currentField);
          currentField = '';
          fieldStart = true;
          i++;
          recordEnded = true;
        } else {
          currentField += ch;
          fieldStart = false;
          i++;
        }
      }
    }
    
    // Handle end of input without newline
    if (!recordEnded) {
      // If we were in quotes at end of input, that's invalid (unclosed quote)
      if (inQuotes) {
        console.log('ERR');
        process.exit(0);
      }
      fields.push(currentField);
    }
    
    // Check for unclosed quote scenario more carefully
    // Actually, if inQuotes is still true when we finish the record, that means the quote was never closed
    // But wait, we handle this above. Let me re-check...
    // When we exit the inner loop due to recordEnded=true, we've already processed the newline.
    // If we exit because i >= len, we check inQuotes above.
    
    // Skip empty lines (single empty field)
    if (fields.length === 1 && fields[0] === '') {
      continue;
    }
    
    records.push(fields);
  }
  
  // Need at least header + possibly data records
  if (records.length === 0) {
    // No valid records at all - but we need a header
    console.log('ERR');
    process.exit(0);
  }
  
  // First record is header
  const header = records[0];
  
  // Header names must be distinct
  const headerSet = new Set();
  for (const h of header) {
    if (headerSet.has(h)) {
      console.log('ERR');
      process.exit(0);
    }
    headerSet.add(h);
  }
  
  // Must include G and V
  const gIndex = header.indexOf(groupName);
  const vIndex = header.indexOf(valueName);
  
  if (gIndex === -1 || vIndex === -1) {
    console.log('ERR');
    process.exit(0);
  }
  
  // Process data records
  const sums = new Map();
  
  for (let r = 1; r < records.length; r++) {
    const record = records[r];
    
    // Must have as many fields as header
    if (record.length !== header.length) {
      console.log('ERR');
      process.exit(0);
    }
    
    const groupVal = record[gIndex];
    const valStr = record[vIndex];
    
    // V field must be an integer: optional '-', then digits
    if (!/^-?\d+$/.test(valStr)) {
      console.log('ERR');
      process.exit(0);
    }
    
    const val = parseInt(valStr, 10);
    
    if (sums.has(groupVal)) {
      sums.set(groupVal, sums.get(groupVal) + val);
    } else {
      sums.set(groupVal, val);
    }
  }
  
  // Output sorted by group value in ascending byte order
  const keys = Array.from(sums.keys());
  keys.sort((a, b) => {
    // Compare byte by byte using Buffer
    const bufA = Buffer.from(a, 'utf8');
    const bufB = Buffer.from(b, 'utf8');
    return bufA.compare(bufB);
  });
  
  if (keys.length === 0) {
    // No data records - print nothing
    return;
  }
  
  for (const key of keys) {
    console.log(key + '\t' + sums.get(key));
  }
}

main();
process.exit(0);

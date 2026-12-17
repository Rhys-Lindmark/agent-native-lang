function parseCSV(input: string): string[][] | null {
  const records: string[][] = [];
  let i = 0;
  const n = input.length;

  while (i < n) {
    // Check if we have an empty line (single empty field record)
    if (input[i] === '\n') {
      i++;
      continue;
    }

    const fields: string[] = [];
    let recordValid = true;

    // Parse fields for this record
    while (true) {
      let field = '';
      
      if (i < n && input[i] === '"') {
        // Quoted field
        i++; // Skip opening quote
        let closed = false;
        
        while (i < n) {
          if (input[i] === '"') {
            if (i + 1 < n && input[i + 1] === '"') {
              // Escaped quote
              field += '"';
              i += 2;
            } else {
              // Closing quote
              i++;
              closed = true;
              break;
            }
          } else {
            field += input[i];
            i++;
          }
        }
        
        if (!closed) {
          return null; // Unclosed quote
        }
        
        // After closing quote, must be comma, newline, or end
        if (i < n && input[i] !== ',' && input[i] !== '\n') {
          return null; // Invalid character after closing quote
        }
      } else {
        // Unquoted field
        while (i < n && input[i] !== ',' && input[i] !== '\n') {
          if (input[i] === '"') {
            return null; // Quote in unquoted field
          }
          field += input[i];
          i++;
        }
      }
      
      fields.push(field);
      
      if (i >= n) {
        break; // End of input
      }
      
      if (input[i] === ',') {
        i++; // Skip comma, continue to next field
      } else if (input[i] === '\n') {
        i++; // Skip newline, end of record
        break;
      }
    }
    
    if (!recordValid) {
      return null;
    }
    
    records.push(fields);
  }
  
  return records;
}

function isValidInteger(str: string): boolean {
  if (str.length === 0) return false;
  
  let start = 0;
  if (str[0] === '-') {
    if (str.length === 1) return false;
    start = 1;
  }
  
  for (let i = start; i < str.length; i++) {
    if (str[i] < '0' || str[i] > '9') {
      return false;
    }
  }
  
  return true;
}

async function main(): Promise<void> {
  // Read all input from stdin
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buffer = new Uint8Array(4096);
  
  while (true) {
    const n = await Deno.stdin.read(buffer);
    if (n === null) break;
    chunks.push(buffer.slice(0, n));
  }
  
  let totalLength = 0;
  for (const chunk of chunks) {
    totalLength += chunk.length;
  }
  
  const allBytes = new Uint8Array(totalLength);
  let offset = 0;
  for (const chunk of chunks) {
    allBytes.set(chunk, offset);
    offset += chunk.length;
  }
  
  const input = decoder.decode(allBytes);
  
  // Parse first line: "G V"
  const firstNewline = input.indexOf('\n');
  let firstLine: string;
  let restInput: string;
  
  if (firstNewline === -1) {
    // No newline at all - invalid (no data records)
    // But we still need to check if first line is valid
    firstLine = input;
    restInput = '';
  } else {
    firstLine = input.substring(0, firstNewline);
    restInput = input.substring(firstNewline + 1);
  }
  
  // Parse "G V"
  const spaceIndex = firstLine.indexOf(' ');
  if (spaceIndex === -1) {
    console.log('ERR');
    return;
  }
  
  const groupCol = firstLine.substring(0, spaceIndex);
  const valueCol = firstLine.substring(spaceIndex + 1);
  
  // Check that there's exactly one space
  if (groupCol.includes(' ') || valueCol.includes(' ') || 
      groupCol.length === 0 || valueCol.length === 0) {
    console.log('ERR');
    return;
  }
  
  // Parse CSV
  const records = parseCSV(restInput);
  if (records === null) {
    console.log('ERR');
    return;
  }
  
  // If no records at all, print nothing
  if (records.length === 0) {
    return;
  }
  
  // First record is header
  const header = records[0];
  
  // Check header names are distinct
  const headerSet = new Set<string>();
  for (const name of header) {
    if (headerSet.has(name)) {
      console.log('ERR');
      return;
    }
    headerSet.add(name);
  }
  
  // Find column indices
  const groupIdx = header.indexOf(groupCol);
  const valueIdx = header.indexOf(valueCol);
  
  if (groupIdx === -1 || valueIdx === -1) {
    console.log('ERR');
    return;
  }
  
  // Process data records
  const sums = new Map<string, number>();
  const numCols = header.length;
  
  for (let r = 1; r < records.length; r++) {
    const record = records[r];
    
    // Check field count
    if (record.length !== numCols) {
      console.log('ERR');
      return;
    }
    
    const groupValue = record[groupIdx];
    const valueStr = record[valueIdx];
    
    // Validate integer
    if (!isValidInteger(valueStr)) {
      console.log('ERR');
      return;
    }
    
    const value = parseInt(valueStr, 10);
    
    // Check for overflow (JavaScript numbers)
    if (!Number.isSafeInteger(value)) {
      console.log('ERR');
      return;
    }
    
    const current = sums.get(groupValue) ?? 0;
    const newSum = current + value;
    
    if (!Number.isSafeInteger(newSum)) {
      console.log('ERR');
      return;
    }
    
    sums.set(groupValue, newSum);
  }
  
  // If no data records, print nothing
  if (sums.size === 0) {
    return;
  }
  
  // Sort by byte order
  const sortedKeys = Array.from(sums.keys()).sort((a, b) => {
    const aBytes = new TextEncoder().encode(a);
    const bBytes = new TextEncoder().encode(b);
    const minLen = Math.min(aBytes.length, bBytes.length);
    
    for (let i = 0; i < minLen; i++) {
      if (aBytes[i] !== bBytes[i]) {
        return aBytes[i] - bBytes[i];
      }
    }
    
    return aBytes.length - bBytes.length;
  });
  
  // Output
  const output: string[] = [];
  for (const key of sortedKeys) {
    output.push(`${key}\t${sums.get(key)}`);
  }
  
  if (output.length > 0) {
    console.log(output.join('\n'));
  }
}

main();

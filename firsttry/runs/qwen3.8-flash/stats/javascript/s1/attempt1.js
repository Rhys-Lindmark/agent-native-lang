const fs = require('fs');

function gcd(a, b) {
  a = Math.abs(a);
  b = Math.abs(b);
  while (b) {
    [a, b] = [b, a % b];
  }
  return a;
}

function main() {
  const input = fs.readFileSync('/dev/stdin', 'utf8');
  
  // Split into lines. Handle trailing newline carefully.
  let lines;
  if (input === '') {
    lines = [];
  } else {
    // Remove the last empty string if input ends with \n
    lines = input.split('\n');
    if (lines.length > 0 && lines[lines.length - 1] === '' && input.endsWith('\n')) {
      lines.pop();
    }
  }

  const integers = [];
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    
    // Empty line: skip it
    if (line === '') {
      continue;
    }
    
    // Validate format: optional '-' followed by one or more decimal digits, no other chars
    // Also check range after parsing
    
    // Check regex: ^-?\d+$ but we need to be careful about leading zeros being allowed (they are)
    // The pattern is exactly: optional minus sign, then one or more digits. No spaces, no plus, etc.
    if (!/^-?[0-9]+$/.test(line)) {
      process.stdout.write(`ERR ${i + 1}\n`);
      process.exit(0);
    }
    
    // Parse value
    let val;
    try {
      val = Number(line);
    } catch (e) {
      process.stdout.write(`ERR ${i + 1}\n`);
      process.exit(0);
    }
    
    // Check range: -1000000000 <= v <= 1000000000
    if (val < -1000000000 || val > 1000000000) {
      process.stdout.write(`ERR ${i + 1}\n`);
      process.exit(0);
    }
    
    // Ensure it's an integer (should be given the regex, but double-check)
    if (!Number.isInteger(val)) {
      process.stdout.write(`ERR ${i + 1}\n`);
      process.exit(0);
    }
    
    integers.push(val);
  }
  
  // If no integers, print EMPTY
  if (integers.length === 0) {
    process.stdout.write('EMPTY\n');
    process.exit(0);
  }
  
  // Compute statistics
  const sum = integers.reduce((a, b) => a + b, 0);
  const min = Math.min(...integers);
  const max = Math.max(...integers);
  
  // Median: sort ascending, take element at index (count - 1) / 2 (integer division)
  const sorted = [...integers].sort((a, b) => a - b);
  const count = sorted.length;
  const medianIndex = Math.floor((count - 1) / 2);
  const median = sorted[medianIndex];
  
  // Mean as reduced fraction p/q where q >= 1
  // mean = sum / count
  let p = sum;
  let q = count;
  
  if (p === 0) {
    // 0/1
    process.stdout.write(`sum ${sum}\nmin ${min} max ${max}\nmedian ${median}\nmean 0/1\n`);
    process.exit(0);
  }
  
  // Reduce fraction
  const g = gcd(p, q);
  p = p / g;
  q = q / g;
  
  // Ensure q >= 1 (it should already be positive since count > 0 and we divided by positive gcd)
  // But if somehow q became negative, flip signs
  if (q < 0) {
    p = -p;
    q = -q;
  }
  
  process.stdout.write(`sum ${sum}\nmin ${min} max ${max}\nmedian ${median}\nmean ${p}/${q}\n`);
  process.exit(0);
}

main();

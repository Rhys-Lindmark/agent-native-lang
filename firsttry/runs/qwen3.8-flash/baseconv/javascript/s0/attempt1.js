const fs = require('fs');

function main() {
  const input = fs.readFileSync('/dev/stdin', 'utf8');
  const lines = input.split('\n');
  
  for (const line of lines) {
    // Skip empty lines? The problem says "Each non-empty input line", so we should process only non-empty lines.
    if (line === '') continue;
    
    const tokens = line.split(' ');
    
    // Check exactly three tokens
    if (tokens.length !== 3) {
      console.log('ERR');
      continue;
    }
    
    const [fStr, tStr, dStr] = tokens;
    
    // Validate F: decimal integer from 2 to 36, no sign, no leading zeros
    if (!isValidBase(fStr)) {
      console.log('ERR');
      continue;
    }
    
    // Validate T: decimal integer from 2 to 36, no sign, no leading zeros
    if (!isValidBase(tStr)) {
      console.log('ERR');
      continue;
    }
    
    const baseFrom = parseInt(fStr, 10);
    const baseTo = parseInt(tStr, 10);
    
    // Validate D: one or more digits valid in base From, using 0-9 and letters a-z/A-Z for 10-35
    // Leading zeros are allowed.
    if (!isValidDigit(dStr, baseFrom)) {
      console.log('ERR');
      continue;
    }
    
    // Convert D from baseFrom to a number (BigInt to handle up to 2^64)
    let value;
    try {
      value = parseBigInt(dStr, baseFrom);
    } catch (e) {
      console.log('ERR');
      continue;
    }
    
    // Check if value >= 2^64
    const TWO_64 = 1n << 64n;
    if (value >= TWO_64) {
      console.log('OVERFLOW');
      continue;
    }
    
    // Convert value to baseTo string
    const result = toBaseString(value, baseTo);
    console.log(result);
  }
}

function isValidBase(str) {
  // Must be non-empty
  if (str.length === 0) return false;
  
  // All characters must be digits
  for (let i = 0; i < str.length; i++) {
    if (str[i] < '0' || str[i] > '9') return false;
  }
  
  // No leading zeros unless the number is just "0" (but bases are 2-36, so "0" is invalid anyway since min is 2)
  // Actually, if str starts with '0' and has length > 1, it's invalid due to leading zeros
  if (str.length > 1 && str[0] === '0') return false;
  
  // Parse as integer
  const num = parseInt(str, 10);
  
  // Must be between 2 and 36 inclusive
  if (num < 2 || num > 36) return false;
  
  return true;
}

function isValidDigit(str, base) {
  // Must be non-empty
  if (str.length === 0) return false;
  
  for (let i = 0; i < str.length; i++) {
    const ch = str[i];
    let digitVal;
    
    if (ch >= '0' && ch <= '9') {
      digitVal = ch.charCodeAt(0) - '0'.charCodeAt(0);
    } else if (ch >= 'a' && ch <= 'z') {
      digitVal = 10 + (ch.charCodeAt(0) - 'a'.charCodeAt(0));
    } else if (ch >= 'A' && ch <= 'Z') {
      digitVal = 10 + (ch.charCodeAt(0) - 'A'.charCodeAt(0));
    } else {
      return false;
    }
    
    if (digitVal >= base) return false;
  }
  
  return true;
}

function parseBigInt(str, base) {
  let result = 0n;
  const baseBig = BigInt(base);
  
  for (let i = 0; i < str.length; i++) {
    const ch = str[i];
    let digitVal;
    
    if (ch >= '0' && ch <= '9') {
      digitVal = ch.charCodeAt(0) - '0'.charCodeAt(0);
    } else if (ch >= 'a' && ch <= 'z') {
      digitVal = 10 + (ch.charCodeAt(0) - 'a'.charCodeAt(0));
    } else if (ch >= 'A' && ch <= 'Z') {
      digitVal = 10 + (ch.charCodeAt(0) - 'A'.charCodeAt(0));
    } else {
      throw new Error('Invalid character');
    }
    
    result = result * baseBig + BigInt(digitVal);
  }
  
  return result;
}

function toBaseString(value, base) {
  if (value === 0n) return '0';
  
  const digits = [];
  const baseBig = BigInt(base);
  let v = value;
  
  while (v > 0n) {
    const remainder = Number(v % baseBig);
    v = v / baseBig;
    
    if (remainder < 10) {
      digits.push(String.fromCharCode('0'.charCodeAt(0) + remainder));
    } else {
      digits.push(String.fromCharCode('a'.charCodeAt(0) + remainder - 10));
    }
  }
  
  return digits.reverse().join('');
}

main();
process.exit(0);

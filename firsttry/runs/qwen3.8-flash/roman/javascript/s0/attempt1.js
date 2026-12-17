const readline = require('readline');

const romanToValue = {
  'M': 1000,
  'D': 500,
  'C': 100,
  'L': 50,
  'X': 10,
  'V': 5,
  'I': 1
};

// Standard subtractive combinations for validation and conversion
const intToRomanMap = [
  [1000, 'M'],
  [900, 'CM'],
  [500, 'D'],
  [400, 'CD'],
  [100, 'C'],
  [90, 'XC'],
  [50, 'L'],
  [40, 'XL'],
  [10, 'X'],
  [9, 'IX'],
  [5, 'V'],
  [4, 'IV'],
  [1, 'I']
];

function intToRoman(num) {
  if (num < 1 || num > 3999) return null;
  let result = '';
  for (const [value, symbol] of intToRomanMap) {
    while (num >= value) {
      result += symbol;
      num -= value;
    }
  }
  return result;
}

function isValidRoman(s) {
  // Must be uppercase only
  if (/[^MDCLXVI]/.test(s)) return false;
  
  // Convert to integer using standard algorithm, then check if it converts back to the same string
  // This ensures canonical form
  
  // First, parse the roman numeral to get its value
  let total = 0;
  for (let i = 0; i < s.length; i++) {
    const currentVal = romanToValue[s[i]];
    if (currentVal === undefined) return false;
    
    const nextVal = (i + 1 < s.length) ? romanToValue[s[i + 1]] : 0;
    
    if (currentVal < nextVal) {
      // Subtractive case: I before V or X, X before L or C, C before D or M
      // Check if this is a valid subtractive pair
      if (!(
        (s[i] === 'I' && (s[i+1] === 'V' || s[i+1] === 'X')) ||
        (s[i] === 'X' && (s[i+1] === 'L' || s[i+1] === 'C')) ||
        (s[i] === 'C' && (s[i+1] === 'D' || s[i+1] === 'M'))
      )) {
        return false;
      }
      total += nextVal - currentVal;
      i++; // Skip the next character as we've processed the pair
    } else {
      total += currentVal;
    }
  }
  
  // Now check if the parsed value, when converted back to Roman, matches the input
  // This validates canonical form (e.g., rejects IIII, IC, VX, etc.)
  const canonical = intToRoman(total);
  if (canonical === null) return false;
  return canonical === s;
}

function romanToInt(s) {
  // Assumes s is already validated as canonical
  let total = 0;
  for (let i = 0; i < s.length; i++) {
    const currentVal = romanToValue[s[i]];
    const nextVal = (i + 1 < s.length) ? romanToValue[s[i + 1]] : 0;
    
    if (currentVal < nextVal) {
      total += nextVal - currentVal;
      i++;
    } else {
      total += currentVal;
    }
  }
  return total;
}

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line) => {
  // Trim trailing newline/whitespace but keep internal structure
  const trimmed = line.trim();
  if (trimmed === '') return;
  
  const parts = trimmed.split(/\s+/);
  const command = parts[0];
  
  try {
    if (command === 'toroman') {
      if (parts.length !== 2) {
        console.log('ERR');
        return;
      }
      const nStr = parts[1];
      // N is a decimal integer with no sign and no leading zero
      if (!/^[1-9]\d*$/.test(nStr)) {
        console.log('ERR');
        return;
      }
      const n = parseInt(nStr, 10);
      if (n < 1 || n > 3999) {
        console.log('ERR');
        return;
      }
      const roman = intToRoman(n);
      console.log(roman);
      
    } else if (command === 'fromroman') {
      if (parts.length !== 2) {
        console.log('ERR');
        return;
      }
      const s = parts[1];
      if (!isValidRoman(s)) {
        console.log('ERR');
        return;
      }
      const val = romanToInt(s);
      console.log(val);
      
    } else if (command === 'add') {
      if (parts.length !== 3) {
        console.log('ERR');
        return;
      }
      const s1 = parts[1];
      const s2 = parts[2];
      
      if (!isValidRoman(s1) || !isValidRoman(s2)) {
        console.log('ERR');
        return;
      }
      
      const v1 = romanToInt(s1);
      const v2 = romanToInt(s2);
      const sum = v1 + v2;
      
      if (sum < 1 || sum > 3999) {
        console.log('ERR');
        return;
      }
      
      const romanSum = intToRoman(sum);
      console.log(romanSum);
      
    } else {
      console.log('ERR');
    }
  } catch (e) {
    console.log('ERR');
  }
});

rl.on('close', () => {
  process.exit(0);
});

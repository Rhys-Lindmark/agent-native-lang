const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

const romanToIntMap = {
  'I': 1,
  'V': 5,
  'X': 10,
  'L': 50,
  'C': 100,
  'D': 500,
  'M': 1000
};

const intToRoman = [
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

function isValidRoman(s) {
  if (typeof s !== 'string' || s.length === 0) return false;
  for (let c of s) {
    if (!romanToIntMap.hasOwnProperty(c)) return false;
  }
  // Check for invalid subtractive forms and repeated chars
  for (let i = 0; i < s.length - 1; i++) {
    const curr = romanToIntMap[s[i]];
    const next = romanToIntMap[s[i + 1]];
    if (curr < next) {
      // Check valid subtractive pairs
      if (!((curr === 1 && (next === 5 || next === 10)) ||
            (curr === 10 && (next === 50 || next === 100)) ||
            (curr === 100 && (next === 500 || next === 1000)))) {
        return false;
      }
      // Check that we don't have more than 3 of the same character before a subtractive pair
      if (i > 0 && s[i] === s[i - 1]) {
        return false;
      }
      // Skip next character as it's part of the subtractive pair
      i++;
    } else {
      // Check for more than 3 consecutive same characters
      if (i > 0 && s[i] === s[i - 1] && s[i] === s[i - 2] && s[i] === s[i - 3]) {
        return false;
      }
    }
  }
  // Final check for more than 3 consecutive same characters at end
  const last3 = s.slice(-3);
  if (last3.length === 3 && last3[0] === last3[1] && last3[1] === last3[2]) {
    return false;
  }
  return true;
}

function fromRoman(s) {
  let total = 0;
  let prevValue = 0;

  for (let i = s.length - 1; i >= 0; i--) {
    const char = s[i];
    const value = romanToIntMap[char];
    if (value < prevValue) {
      total -= value;
    } else {
      total += value;
    }
    prevValue = value;
  }

  return total;
}

function toRoman(num) {
  if (num < 1 || num > 3999 || !Number.isInteger(num)) {
    return null;
  }

  let result = '';
  for (const [value, symbol] of intToRoman) {
    while (num >= value) {
      result += symbol;
      num -= value;
    }
  }

  return result;
}

function processLine(line) {
  const tokens = line.trim().split(/\s+/);
  if (tokens.length === 0) return 'ERR';

  const command = tokens[0];

  try {
    if (command === 'toroman' && tokens.length === 2) {
      const num = parseInt(tokens[1], 10);
      if (isNaN(num) || tokens[1][0] === '0' || num < 1 || num > 3999) {
        return 'ERR';
      }
      return toRoman(num);
    } else if (command === 'fromroman' && tokens.length === 2) {
      const roman = tokens[1];
      if (!isValidRoman(roman)) {
        return 'ERR';
      }
      const num = fromRoman(roman);
      if (num < 1 || num > 3999) {
        return 'ERR';
      }
      return num.toString();
    } else if (command === 'add' && tokens.length === 3) {
      const roman1 = tokens[1];
      const roman2 = tokens[2];
      if (!isValidRoman(roman1) || !isValidRoman(roman2)) {
        return 'ERR';
      }
      const num1 = fromRoman(roman1);
      const num2 = fromRoman(roman2);
      const sum = num1 + num2;
      if (sum < 1 || sum > 3999) {
        return 'ERR';
      }
      return toRoman(sum);
    } else {
      return 'ERR';
    }
  } catch (e) {
    return 'ERR';
  }
}

rl.on('line', (line) => {
  const result = processLine(line);
  console.log(result);
});

rl.on('close', () => {
  process.exit(0);
});

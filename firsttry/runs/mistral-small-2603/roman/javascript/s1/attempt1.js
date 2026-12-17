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

function isValidRoman(str) {
  if (str.length === 0) return false;
  if (!/^[IVXLCDM]+$/.test(str)) return false;

  // Check for invalid subtractive forms
  const invalidPatterns = [
    /IIII/, /VV/, /XXXX/, /LL/, /CCCC/, /DD/, /MMMM/,
    /IL/, /IC/, /ID/, /IM/,
    /VX/, /VL/, /VC/, /VD/, /VM/,
    /XD/, /XM/,
    /LC/, /LD/, /LM/,
    /DM/
  ];

  for (const pattern of invalidPatterns) {
    if (pattern.test(str)) return false;
  }

  // Check subtractive notation rules
  for (let i = 0; i < str.length - 1; i++) {
    const curr = romanToIntMap[str[i]];
    const next = romanToIntMap[str[i + 1]];
    if (curr < next) {
      // Only certain subtractive combinations are valid
      if (!((curr === 1 && (next === 5 || next === 10)) ||
            (curr === 10 && (next === 50 || next === 100)) ||
            (curr === 100 && (next === 500 || next === 1000)))) {
        return false;
      }
      i++; // Skip next character as it's part of subtractive pair
    }
  }

  return true;
}

function romanToInt(str) {
  let result = 0;
  for (let i = 0; i < str.length; i++) {
    const curr = romanToIntMap[str[i]];
    const next = romanToIntMap[str[i + 1]];
    if (next && curr < next) {
      result += next - curr;
      i++;
    } else {
      result += curr;
    }
  }
  return result;
}

function intToRoman(num) {
  if (num < 1 || num > 3999) return null;

  const val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
  const sym = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I'];

  let result = '';
  for (let i = 0; i < val.length; i++) {
    while (num >= val[i]) {
      result += sym[i];
      num -= val[i];
    }
  }
  return result;
}

function processLine(line) {
  const parts = line.trim().split(/\s+/);
  if (parts.length === 0) return 'ERR';

  const cmd = parts[0];

  try {
    if (cmd === 'toroman') {
      if (parts.length !== 2) return 'ERR';
      const num = parseInt(parts[1], 10);
      if (isNaN(num) || num < 1 || num > 3999 || parts[1][0] === '0' || !/^\d+$/.test(parts[1])) {
        return 'ERR';
      }
      return intToRoman(num);
    } else if (cmd === 'fromroman') {
      if (parts.length !== 2) return 'ERR';
      const str = parts[1];
      if (!isValidRoman(str) || romanToInt(str) < 1 || romanToInt(str) > 3999) {
        return 'ERR';
      }
      return romanToInt(str).toString();
    } else if (cmd === 'add') {
      if (parts.length !== 3) return 'ERR';
      const str1 = parts[1];
      const str2 = parts[2];
      if (!isValidRoman(str1) || !isValidRoman(str2) ||
          romanToInt(str1) < 1 || romanToInt(str1) > 3999 ||
          romanToInt(str2) < 1 || romanToInt(str2) > 3999) {
        return 'ERR';
      }
      const sum = romanToInt(str1) + romanToInt(str2);
      if (sum < 1 || sum > 3999) return 'ERR';
      return intToRoman(sum);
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

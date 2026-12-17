const readline = require('readline');

function intToRoman(num) {
    if (num < 1 || num > 3999) return null;
    
    const values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    const symbols = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I'];
    
    let result = '';
    for (let i = 0; i < values.length; i++) {
        while (num >= values[i]) {
            result += symbols[i];
            num -= values[i];
        }
    }
    return result;
}

function romanToInt(roman) {
    if (!roman || typeof roman !== 'string') return null;
    
    // Check that the string is canonical by converting back
    const map = { 'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000 };
    
    // First, validate characters are only valid Roman numeral characters
    for (const ch of roman) {
        if (!(ch in map)) return null;
    }
    
    // Convert to integer
    let total = 0;
    let prevValue = 0;
    for (let i = roman.length - 1; i >= 0; i--) {
        const val = map[roman[i]];
        if (val < prevValue) {
            total -= val;
        } else {
            total += val;
            prevValue = val;
        }
    }
    
    // Validate range
    if (total < 1 || total > 3999) return null;
    
    // Validate canonical form: convert back and compare
    const canonical = intToRoman(total);
    if (canonical !== roman) return null;
    
    return total;
}

function isValidDecimalInteger(s) {
    // Must be a non-empty string of digits with no leading zeros (except "0" itself, but 0 is not in range 1-3999)
    if (!s || s.length === 0) return false;
    if (!/^[0-9]+$/.test(s)) return false;
    if (s.length > 1 && s[0] === '0') return false;
    const num = parseInt(s, 10);
    if (isNaN(num)) return false;
    if (num < 1 || num > 3999) return false;
    return true;
}

function processLine(line) {
    const trimmed = line.trim();
    if (trimmed === '') return null; // skip blank lines
    
    const tokens = trimmed.split(/\s+/);
    if (tokens.length === 0) return null;
    
    const cmd = tokens[0];
    
    if (cmd === 'toroman') {
        if (tokens.length !== 2) return 'ERR';
        const arg = tokens[1];
        if (!isValidDecimalInteger(arg)) return 'ERR';
        const num = parseInt(arg, 10);
        const roman = intToRoman(num);
        if (roman === null) return 'ERR';
        return roman;
    } else if (cmd === 'fromroman') {
        if (tokens.length !== 2) return 'ERR';
        const arg = tokens[1];
        const val = romanToInt(arg);
        if (val === null) return 'ERR';
        return String(val);
    } else if (cmd === 'add') {
        if (tokens.length !== 3) return 'ERR';
        const arg1 = tokens[1];
        const arg2 = tokens[2];
        const val1 = romanToInt(arg1);
        const val2 = romanToInt(arg2);
        if (val1 === null || val2 === null) return 'ERR';
        const sum = val1 + val2;
        if (sum < 1 || sum > 3999) return 'ERR';
        const roman = intToRoman(sum);
        if (roman === null) return 'ERR';
        return roman;
    } else {
        return 'ERR';
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    const result = processLine(line);
    if (result !== null) {
        console.log(result);
    }
});

rl.on('close', () => {
    process.exit(0);
});

/// <reference types="node" />

type Command = 'toroman' | 'fromroman' | 'add' | null;

function isInteger(s: string): boolean {
    return /^[1-9][0-9]*$/.test(s);
}

function toRoman(num: number): string {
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

function fromRoman(s: string): number {
    const romanToInt: Record<string, number> = {
        'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000
    };
    let total = 0;
    let prevValue = 0;
    for (let i = s.length - 1; i >= 0; i--) {
        const char = s[i];
        const value = romanToInt[char];
        if (value === undefined) throw new Error('Invalid');
        if (value < prevValue) {
            total -= value;
        } else {
            total += value;
        }
        prevValue = value;
    }
    return total;
}

function validateRoman(s: string): boolean {
    // Check for invalid characters
    if (!/^[IVXLCDM]+$/.test(s)) return false;
    // Check for invalid subtractive combinations
    if (/IIII|XXXX|CCCC|MMMM|VV|LL|DD|IL|IC|ID|XD|XM|VX|LC|DM/.test(s)) return false;
    // Check if the numeral converts back correctly
    try {
        const num = fromRoman(s);
        return toRoman(num) === s;
    } catch {
        return false;
    }
}

function processLine(line: string): string {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length === 0) return 'ERR';

    const command = tokens[0] as Command;

    if (command === 'toroman') {
        if (tokens.length !== 2 || !isInteger(tokens[1])) return 'ERR';
        const num = parseInt(tokens[1], 10);
        if (num < 1 || num > 3999) return 'ERR';
        return toRoman(num);
    } else if (command === 'fromroman') {
        if (tokens.length !== 2) return 'ERR';
        const s = tokens[1];
        if (!validateRoman(s)) return 'ERR';
        try {
            const num = fromRoman(s);
            if (num < 1 || num > 3999) return 'ERR';
            return num.toString();
        } catch {
            return 'ERR';
        }
    } else if (command === 'add') {
        if (tokens.length !== 3) return 'ERR';
        const s1 = tokens[1];
        const s2 = tokens[2];
        if (!validateRoman(s1) || !validateRoman(s2)) return 'ERR';
        try {
            const num1 = fromRoman(s1);
            const num2 = fromRoman(s2);
            const sum = num1 + num2;
            if (sum < 1 || sum > 3999) return 'ERR';
            return toRoman(sum);
        } catch {
            return 'ERR';
        }
    } else {
        return 'ERR';
    }
}

process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
    const lines = chunk.toString().split(/\r?\n/);
    for (const line of lines) {
        if (line.trim() === '') continue;
        const result = processLine(line);
        console.log(result);
    }
});

process.stdin.on('end', () => {
    process.exit(0);
});

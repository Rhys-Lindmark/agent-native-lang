// roman-converter.ts
/// <reference types="node" />

function intToRoman(num: number): string | null {
    if (num < 1 || num > 3999) return null;

    const val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    const syb = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I'];

    let roman = '';
    for (let i = 0; i < val.length && num > 0; i++) {
        while (num >= val[i]) {
            roman += syb[i];
            num -= val[i];
        }
    }
    return roman;
}

function romanToInt(s: string): number | null {
    const romanMap: Record<string, number> = {
        'M': 1000, 'CM': 900, 'D': 500, 'CD': 400,
        'C': 100, 'XC': 90, 'L': 50, 'XL': 40,
        'X': 10, 'IX': 9, 'V': 5, 'IV': 4, 'I': 1
    };

    let total = 0;
    let i = 0;
    while (i < s.length) {
        if (i + 1 < s.length) {
            const twoChar = s.substring(i, i + 2);
            if (romanMap[twoChar] !== undefined) {
                total += romanMap[twoChar];
                i += 2;
                continue;
            }
        }
        const oneChar = s[i];
        if (romanMap[oneChar] === undefined) return null;
        total += romanMap[oneChar];
        i++;
    }

    // Validate that the roman numeral is in canonical form
    const canonical = intToRoman(total);
    if (canonical === null || canonical !== s) return null;

    return total;
}

function processLine(line: string): string {
    const parts = line.trim().split(/\s+/);
    if (parts.length === 0) return 'ERR';

    const command = parts[0].toLowerCase();
    if (command === 'toroman' && parts.length === 2) {
        const num = parseInt(parts[1], 10);
        if (isNaN(num) || parts[1].startsWith('0') || parts[1].length > 4) {
            return 'ERR';
        }
        const roman = intToRoman(num);
        return roman !== null ? roman : 'ERR';
    } else if (command === 'fromroman' && parts.length === 2) {
        const value = romanToInt(parts[1]);
        return value !== null ? value.toString() : 'ERR';
    } else if (command === 'add' && parts.length === 3) {
        const val1 = romanToInt(parts[1]);
        const val2 = romanToInt(parts[2]);
        if (val1 === null || val2 === null) return 'ERR';

        const sum = val1 + val2;
        if (sum < 1 || sum > 3999) return 'ERR';

        const romanSum = intToRoman(sum);
        return romanSum !== null ? romanSum : 'ERR';
    }

    return 'ERR';
}

function main() {
    const readline = require('readline');
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    rl.on('line', (line: string) => {
        const result = processLine(line);
        console.log(result);
    });

    rl.on('close', () => {
        process.exit(0);
    });
}

main();

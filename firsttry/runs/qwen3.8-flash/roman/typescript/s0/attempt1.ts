#!/usr/bin/env node

// Convert between integers and Roman numerals (1 to 3999)

const ROMAN_VALUES: [number, string][] = [
    [1000, "M"],
    [900, "CM"],
    [500, "D"],
    [400, "CD"],
    [100, "C"],
    [90, "XC"],
    [50, "L"],
    [40, "XL"],
    [10, "X"],
    [9, "IX"],
    [5, "V"],
    [4, "IV"],
    [1, "I"],
];

function intToRoman(num: number): string | null {
    if (num < 1 || num > 3999) {
        return null;
    }
    let result = "";
    for (const [value, symbol] of ROMAN_VALUES) {
        while (num >= value) {
            result += symbol;
            num -= value;
        }
    }
    return result;
}

function romanToInt(s: string): number | null {
    // Check that the string is non-empty and contains only valid Roman numeral characters
    if (s.length === 0) {
        return null;
    }
    const validChars = new Set("MDCLXVI");
    for (const ch of s) {
        if (!validChars.has(ch)) {
            return null;
        }
    }

    // Map each character to its value
    const charValues: Record<string, number> = {
        "M": 1000,
        "D": 500,
        "C": 100,
        "L": 50,
        "X": 10,
        "V": 5,
        "I": 1,
    };

    let total = 0;
    for (let i = 0; i < s.length; i++) {
        const currentVal = charValues[s[i]];
        if (i + 1 < s.length) {
            const nextVal = charValues[s[i + 1]];
            if (currentVal < nextVal) {
                // Subtractive notation
                total -= currentVal;
            } else {
                total += currentVal;
            }
        } else {
            total += currentVal;
        }
    }

    // Verify that the computed integer converts back to the same canonical Roman numeral
    const canonical = intToRoman(total);
    if (canonical !== s) {
        return null;
    }

    return total;
}

function processLine(line: string): string {
    const trimmed = line.trim();
    if (trimmed.length === 0) {
        return "";
    }

    const tokens = trimmed.split(/\s+/);
    if (tokens.length < 2) {
        return "ERR";
    }

    const command = tokens[0];

    if (command === "toroman") {
        if (tokens.length !== 2) {
            return "ERR";
        }
        const nStr = tokens[1];
        // Must be a decimal integer with no sign and no leading zero
        if (!/^[1-9][0-9]*$/.test(nStr)) {
            return "ERR";
        }
        const n = parseInt(nStr, 10);
        if (n < 1 || n > 3999) {
            return "ERR";
        }
        const roman = intToRoman(n);
        if (roman === null) {
            return "ERR";
        }
        return roman;
    } else if (command === "fromroman") {
        if (tokens.length !== 2) {
            return "ERR";
        }
        const s = tokens[1];
        const val = romanToInt(s);
        if (val === null) {
            return "ERR";
        }
        return val.toString();
    } else if (command === "add") {
        if (tokens.length !== 3) {
            return "ERR";
        }
        const s1 = tokens[1];
        const s2 = tokens[2];
        const v1 = romanToInt(s1);
        const v2 = romanToInt(s2);
        if (v1 === null || v2 === null) {
            return "ERR";
        }
        const sum = v1 + v2;
        if (sum < 1 || sum > 3999) {
            return "ERR";
        }
        const romanSum = intToRoman(sum);
        if (romanSum === null) {
            return "ERR";
        }
        return romanSum;
    } else {
        return "ERR";
    }
}

function main(): void {
    const input = require('fs').readFileSync(0, 'utf8');
    const lines = input.split('\n');
    const outputs: string[] = [];

    for (const line of lines) {
        const result = processLine(line);
        if (result !== "") {
            outputs.push(result);
        }
    }

    if (outputs.length > 0) {
        console.log(outputs.join('\n'));
    }
}

main();

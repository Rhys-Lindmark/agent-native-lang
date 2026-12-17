import * as readline from 'readline';

// Mapping of integer values to Roman numeral strings, in descending order
const ROMAN_VALUES: [number, string][] = [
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

/**
 * Converts an integer (1-3999) to its canonical Roman numeral representation.
 */
function intToRoman(num: number): string {
    if (num < 1 || num > 3999) {
        throw new Error("Out of range");
    }
    let result = '';
    for (const [value, symbol] of ROMAN_VALUES) {
        while (num >= value) {
            result += symbol;
            num -= value;
        }
    }
    return result;
}

/**
 * Validates a Roman numeral string and returns its integer value if valid.
 * Returns null if the input is not a canonical Roman numeral in 1..3999.
 */
function romanToInt(roman: string): number | null {
    // Check for empty string or invalid characters first
    if (!roman || !/^[MDCLXVI]+$/.test(roman)) {
        return null;
    }

    const charValues: { [key: string]: number } = {
        'M': 1000,
        'D': 500,
        'C': 100,
        'L': 50,
        'X': 10,
        'V': 5,
        'I': 1
    };

    let total = 0;
    let prevValue = 0;

    // Parse from right to left or left to right with lookahead logic
    // Standard algorithm: iterate left to right, subtract if current < next
    for (let i = 0; i < roman.length; i++) {
        const currChar = roman[i];
        const currVal = charValues[currChar];
        
        if (currVal === undefined) {
            return null;
        }

        // If current value is less than next value, it's a subtractive pair
        if (i + 1 < roman.length) {
            const nextChar = roman[i + 1];
            const nextVal = charValues[nextChar];
            
            if (nextVal === undefined) {
                return null;
            }

            if (currVal < nextVal) {
                // Valid subtractive pairs only: IV, IX, XL, XC, CD, CM
                // Also check that we aren't doing invalid things like IC, VX etc implicitly by 
                // ensuring the resulting number converts back to the same string.
                total -= currVal;
                continue;
            }
        }
        total += currVal;
    }

    // Validate range
    if (total < 1 || total > 3999) {
        return null;
    }

    // The strongest validation: convert back to Roman and compare
    try {
        const canonical = intToRoman(total);
        if (canonical !== roman) {
            return null;
        }
    } catch (e) {
        return null;
    }

    return total;
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    const lines: string[] = [];
    
    for await (const line of rl) {
        lines.push(line);
    }

    for (const line of lines) {
        // Trim leading/trailing whitespace but keep internal structure for token splitting
        const trimmedLine = line.trim();
        
        // Skip blank lines? The prompt says "Each non-blank input line".
        // If a line is entirely whitespace, it's blank.
        if (trimmedLine === '') {
            continue;
        }

        const tokens = trimmedLine.split(/\s+/);
        
        // We expect specific formats. Let's process based on command.
        let output = "ERR";

        try {
            if (tokens.length === 2 && tokens[0] === 'toroman') {
                const arg = tokens[1];
                // N is a decimal integer with no sign and no leading zero.
                // Regex: ^[1-9][0-9]*$ ensures no leading zero and positive.
                // Also must be within 1..3999.
                if (/^[1-9][0-9]*$/.test(arg)) {
                    const num = parseInt(arg, 10);
                    if (num >= 1 && num <= 3999) {
                        output = intToRoman(num);
                    } else {
                        output = "ERR";
                    }
                } else {
                    output = "ERR";
                }
            } else if (tokens.length === 2 && tokens[0] === 'fromroman') {
                const arg = tokens[1];
                const val = romanToInt(arg);
                if (val !== null) {
                    output = val.toString();
                } else {
                    output = "ERR";
                }
            } else if (tokens.length === 3 && tokens[0] === 'add') {
                const s = tokens[1];
                const t = tokens[2];
                const valS = romanToInt(s);
                const valT = romanToInt(t);
                
                if (valS !== null && valT !== null) {
                    const sum = valS + valT;
                    if (sum >= 1 && sum <= 3999) {
                        output = intToRoman(sum);
                    } else {
                        output = "ERR";
                    }
                } else {
                    output = "ERR";
                }
            } else {
                output = "ERR";
            }
        } catch (e) {
            output = "ERR";
        }

        console.log(output);
    }

    process.exit(0);
}

main().catch(() => {
    process.exit(0);
});

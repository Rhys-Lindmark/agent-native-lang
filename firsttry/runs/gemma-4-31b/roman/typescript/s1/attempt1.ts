import * as readline from 'node:readline';

/**
 * Roman Numeral Converter
 * Constraints: 1 to 3999
 * Target: es2022, CommonJS, Node 22
 */

const ROMAN_MAP: { val: number; sym: string }[] = [
    { val: 1000, sym: 'M' },
    { val: 900, sym: 'CM' },
    { val: 500, sym: 'D' },
    { val: 400, sym: 'CD' },
    { val: 100, sym: 'C' },
    { val: 90, sym: 'XC' },
    { val: 50, sym: 'L' },
    { val: 40, sym: 'XL' },
    { val: 10, sym: 'X' },
    { val: 9, sym: 'IX' },
    { val: 5, sym: 'V' },
    { val: 4, sym: 'IV' },
    { val: 1, sym: 'I' },
];

function toRoman(num: number): string {
    let result = '';
    let remaining = num;
    for (const entry of ROMAN_MAP) {
        while (remaining >= entry.val) {
            result += entry.sym;
            remaining -= entry.val;
        }
    }
    return result;
}

function fromRoman(s: string): number | null {
    // Validate uppercase and allowed characters
    if (!/^[MDCLXVI]+$/.test(s)) return null;

    const values: Record<string, number> = {
        'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000
    };

    let total = 0;
    for (let i = 0; i < s.length; i++) {
        const current = values[s[i]];
        const next = i + 1 < s.length ? values[s[i + 1]] : 0;

        if (next > current) {
            total += (next - current);
            i++;
        } else {
            total += current;
        }
    }

    // Validation: To ensure it's the "canonical" form, 
    // we convert the result back to Roman and compare.
    if (total < 1 || total > 3999 || toRoman(total) !== s) {
        return null;
    }

    return total;
}

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

rl.on('line', (line: string) => {
    const trimmed = line.trim();
    if (trimmed === '') return;

    const parts = trimmed.split(' ');
    const command = parts[0];

    if (command === 'toroman') {
        const arg = parts[1];
        // Validate: No sign, no leading zero, numeric, 1-3999
        if (arg && /^[1-9]\d*$/.test(arg)) {
            const num = parseInt(arg, 10);
            if (num >= 1 && num <= 3999) {
                process.stdout.write(toRoman(num) + '\n');
                return;
            }
        }
        process.stdout.write('ERR\n');
    } else if (command === 'fromroman') {
        const arg = parts[1];
        if (arg) {
            const val = fromRoman(arg);
            if (val !== null) {
                process.stdout.write(val.toString() + '\n');
                return;
            }
        }
        process.stdout.write('ERR\n');
    } else if (command === 'add') {
        const s1 = parts[1];
        const s2 = parts[2];
        if (s1 && s2) {
            const v1 = fromRoman(s1);
            const v2 = fromRoman(s2);
            if (v1 !== null && v2 !== null) {
                const sum = v1 + v2;
                if (sum >= 1 && sum <= 3999) {
                    process.stdout.write(toRoman(sum) + '\n');
                    return;
                }
            }
        }
        process.stdout.write('ERR\n');
    } else {
        process.stdout.write('ERR\n');
    }
});

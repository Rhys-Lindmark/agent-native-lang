import * as readline from 'node:readline';

const ROMAN_MAP: { [key: string]: number } = {
    'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000
};

const VAL_TO_ROMAN: { val: number; sym: string }[] = [
    { val: 1000, sym: 'M' }, { val: 900, sym: 'CM' }, { val: 500, sym: 'D' },
    { val: 400, sym: 'CD' }, { val: 100, sym: 'C' }, { val: 90, sym: 'XC' },
    { val: 50, sym: 'L' }, { val: 40, sym: 'XL' }, { val: 10, sym: 'X' },
    { val: 9, sym: 'IX' }, { val: 5, sym: 'V' }, { val: 4, sym: 'IV' },
    { val: 1, sym: 'I' }
];

function toRoman(num: number): string {
    let result = '';
    let n = num;
    for (const entry of VAL_TO_ROMAN) {
        while (n >= entry.val) {
            result += entry.sym;
            n -= entry.val;
        }
    }
    return result;
}

function fromRoman(s: string): number | null {
    let total = 0;
    let prevValue = 0;
    
    // Validate characters and basic structure
    if (!/^[IVXLCDM]+$/.test(s)) return null;

    for (let i = s.length - 1; i >= 0; i--) {
        const currentVal = ROMAN_MAP[s[i]];
        if (currentVal < prevValue) {
            total -= currentVal;
        } else {
            total += currentVal;
        }
        prevValue = currentVal;
    }

    // To ensure it is "canonical", we convert the result back to Roman
    // and check if it matches the original string.
    if (total < 1 || total > 3999) return null;
    if (toRoman(total) !== s) return null;

    return total;
}

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

rl.on('line', (line) => {
    const trimmed = line.trim();
    if (trimmed === '') return;

    const parts = trimmed.split(' ');
    const cmd = parts[0];

    if (cmd === 'toroman') {
        const arg = parts[1];
        if (!arg) {
            process.stdout.write('ERR\n');
            return;
        }
        // Check for leading zero or sign
        if (!/^[1-9][0-9]*$/.test(arg)) {
            process.stdout.write('ERR\n');
            return;
        }
        const val = parseInt(arg, 10);
        if (val < 1 || val > 3999) {
            process.stdout.write('ERR\n');
        } else {
            process.stdout.write(toRoman(val) + '\n');
        }
    } else if (cmd === 'fromroman') {
        const arg = parts[1];
        if (!arg) {
            process.stdout.write('ERR\n');
            return;
        }
        const val = fromRoman(arg);
        if (val === null) {
            process.stdout.write('ERR\n');
        } else {
            process.stdout.write(val + '\n');
        }
    } else if (cmd === 'add') {
        const s1 = parts[1];
        const s2 = parts[2];
        if (!s1 || !s2) {
            process.stdout.write('ERR\n');
            return;
        }
        const v1 = fromRoman(s1);
        const v2 = fromRoman(s2);
        if (v1 === null || v2 === null) {
            process.stdout.write('ERR\n');
        } else {
            const sum = v1 + v2;
            if (sum < 1 || sum > 3999) {
                process.stdout.write('ERR\n');
            } else {
                process.stdout.write(toRoman(sum) + '\n');
            }
        }
    } else {
        process.stdout.write('ERR\n');
    }
});

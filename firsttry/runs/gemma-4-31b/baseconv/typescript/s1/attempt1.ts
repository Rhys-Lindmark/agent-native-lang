import * as readline from 'node:readline';

/**
 * Task: Convert non-negative integers between bases.
 * Constraints: 
 * - Bases F, T: 2-36, no leading zeros, no signs.
 * - Digit D: Valid for base F, case-insensitive.
 * - Max value: < 2^64 (18,446,744,073,709,551,616).
 */

const MAX_VALUE = 2n ** 64n;

function isValidBase(s: string): boolean {
    if (!/^\d+$/.test(s)) return false;
    if (s.length > 1 && s[0] === '0') return false;
    const n = parseInt(s, 10);
    return n >= 2 && n <= 36;
}

function charToVal(c: string): number {
    const code = c.charCodeAt(0);
    if (code >= 48 && code <= 57) return code - 48; // 0-9
    if (code >= 65 && code <= 90) return code - 55; // A-Z (10-35)
    if (code >= 97 && code <= 122) return code - 87; // a-z (10-35)
    return -1;
}

function valToChar(v: bigint): string {
    if (v < 10n) return (v).toString();
    return String.fromCharCode(Number(v) - 10 + 97);
}

function solve() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    rl.on('line', (line) => {
        if (line.trim() === '') return;

        const tokens = line.split(' ');
        if (tokens.length !== 3) {
            process.stdout.write('ERR\n');
            return;
        }

        const [fStr, tStr, dStr] = tokens;

        if (!isValidBase(fStr) || !isValidBase(tStr)) {
            process.stdout.write('ERR\n');
            return;
        }

        const F = parseInt(fStr, 10);
        const T = parseInt(tStr, 10);

        let decimalValue = 0n;
        for (let i = 0; i < dStr.length; i++) {
            const val = charToVal(dStr[i]);
            if (val < 0 || val >= F) {
                process.stdout.write('ERR\n');
                return;
            }
            decimalValue = decimalValue * BigInt(F) + BigInt(val);
        }

        if (decimalValue >= MAX_VALUE) {
            process.stdout.write('OVERFLOW\n');
            return;
        }

        if (decimalValue === 0n) {
            process.stdout.write('0\n');
            return;
        }

        let result = '';
        let temp = decimalValue;
        while (temp > 0n) {
            result = valToChar(temp % BigInt(T)) + result;
            temp = temp / BigInt(T);
        }
        process.stdout.write(result + '\n');
    });
}

solve();

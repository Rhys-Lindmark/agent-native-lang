import * as readline from 'node:readline';

/**
 * Task: Convert non-negative integers between bases (2-36).
 * Max value: 2^64 - 1.
 * 
 * Since we need to handle values up to 2^64 - 1, we use BigInt.
 * BigInt can handle arbitrarily large numbers, allowing us to check for OVERFLOW.
 */

const MAX_VAL = 2n ** 64n;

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

        // Validate F and T: decimal integer 2-36, no sign, no leading zeros
        const validateBase = (s: string): number | null => {
            if (!/^\d+$/.test(s)) return null;
            if (s.length > 1 && s[0] === '0') return null;
            const val = parseInt(s, 10);
            if (isNaN(val) || val < 2 || val > 36) return null;
            return val;
        };

        const F = validateBase(fStr);
        const T = validateBase(tStr);

        if (F === null || T === null) {
            process.stdout.write('ERR\n');
            return;
        }

        // Validate D: digits valid in base F
        const digitMap = '0123456789abcdefghijklmnopqrstuvwxyz';
        let decimalValue = 0n;
        
        for (let i = 0; i < dStr.length; i++) {
            const char = dStr[i].toLowerCase();
            const digitValue = digitMap.indexOf(char);
            
            if (digitValue === -1 || digitValue >= F) {
                process.stdout.write('ERR\n');
                return;
            }
            decimalValue = decimalValue * BigInt(F) + BigInt(digitValue);
        }

        // Check Overflow
        if (decimalValue >= MAX_VAL) {
            process.stdout.write('OVERFLOW\n');
            return;
        }

        // Convert to base T
        if (decimalValue === 0n) {
            process.stdout.write('0\n');
            return;
        }

        let result = '';
        let tempVal = decimalValue;
        const bigT = BigInt(T);

        while (tempVal > 0n) {
            const rem = Number(tempVal % bigT);
            result = digitMap[rem] + result;
            tempVal = tempVal / bigT;
        }

        process.stdout.write(result + '\n');
    });
}

solve();

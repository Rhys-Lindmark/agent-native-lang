const fs = require('fs');

/**
 * The task requires handling numbers up to 2^64. 
 * JavaScript's BigInt is perfect for this as it handles arbitrary precision integers.
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        if (line.trim() === '' && line === lines[lines.length - 1]) continue; 
        // Note: The prompt says "non-empty input line", but usually we process all lines.
        // We will handle whitespace-only lines as per the "exactly three tokens" rule.
        
        if (line === '') continue;

        const tokens = line.split(' ');
        if (tokens.length !== 3) {
            process.stdout.write('ERR\n');
            continue;
        }

        const [fStr, tStr, dStr] = tokens;

        // Validate F and T: decimal integer 2-36, no sign, no leading zeros
        const isBaseValid = (s) => {
            if (!/^\d+$/.test(s)) return false;
            if (s.length > 1 && s[0] === '0') return false;
            const val = parseInt(s, 10);
            return val >= 2 && val <= 36;
        };

        if (!isBaseValid(fStr) || !isBaseValid(tStr)) {
            process.stdout.write('ERR\n');
            continue;
        }

        const F = parseInt(fStr, 10);
        const T = parseInt(tStr, 10);

        // Validate D: must be one or more digits valid in base F
        if (dStr.length === 0) {
            process.stdout.write('ERR\n');
            continue;
        }

        let decimalValue = 0n;
        let validD = true;
        const digits = "0123456789abcdefghijklmnopqrstuvwxyz";

        for (let char of dStr.toLowerCase()) {
            const val = digits.indexOf(char);
            if (val === -1 || val >= F) {
                validD = false;
                break;
            }
            decimalValue = decimalValue * BigInt(F) + BigInt(val);
        }

        if (!validD) {
            process.stdout.write('ERR\n');
            continue;
        }

        // Overflow check: 2^64
        const LIMIT = 1n << 64n;
        if (decimalValue >= LIMIT) {
            process.stdout.write('OVERFLOW\n');
            continue;
        }

        // Convert decimalValue to base T
        if (decimalValue === 0n) {
            process.stdout.write('0\n');
        } else {
            let result = "";
            let tempVal = decimalValue;
            const bigT = BigInt(T);
            while (tempVal > 0n) {
                result = digits[Number(tempVal % bigT)] + result;
                tempVal = tempVal / bigT;
            }
            process.stdout.write(result + '\n');
        }
    }
}

solve();

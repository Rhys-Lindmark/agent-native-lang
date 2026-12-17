"use strict";

const fs = require('fs');

/**
 * The problem requires handling values up to 2^64. 
 * JavaScript's BigInt is perfect for this as it handles arbitrary precision integers.
 */
function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    const MAX_VALUE = 2n ** 64n;

    for (let line of lines) {
        const trimmed = line.trimEnd();
        if (trimmed === "") continue;

        const tokens = trimmed.split(' ');
        if (tokens.length !== 3) {
            process.stdout.write("ERR\n");
            continue;
        }

        const [fStr, tStr, dStr] = tokens;

        // Validate F and T: decimal integers 2-36, no sign, no leading zeros
        const validateBase = (s) => {
            if (!/^[1-9][0-9]*$/.test(s)) return false;
            const val = parseInt(s, 10);
            return val >= 2 && val <= 36;
        };

        if (!validateBase(fStr) || !validateBase(tStr)) {
            process.stdout.write("ERR\n");
            continue;
        }

        const F = parseInt(fStr, 10);
        const T = parseInt(tStr, 10);

        // Validate D: one or more digits valid in base F
        if (dStr.length === 0) {
            process.stdout.write("ERR\n");
            continue;
        }

        let decimalValue = 0n;
        let isValidD = true;
        const charset = "0123456789abcdefghijklmnopqrstuvwxyz";

        for (let char of dStr.toLowerCase()) {
            const digitValue = charset.indexOf(char);
            if (digitValue === -1 || digitValue >= F) {
                isValidD = false;
                break;
            }
            decimalValue = decimalValue * BigInt(F) + BigInt(digitValue);
        }

        if (!isValidD) {
            process.stdout.write("ERR\n");
            continue;
        }

        if (decimalValue >= MAX_VALUE) {
            process.stdout.write("OVERFLOW\n");
            continue;
        }

        // Convert decimalValue to base T
        if (decimalValue === 0n) {
            process.stdout.write("0\n");
        } else {
            let result = "";
            let tempVal = decimalValue;
            while (tempVal > 0n) {
                let rem = Number(tempVal % BigInt(T));
                result = charset[rem] + result;
                tempVal = tempVal / BigInt(T);
            }
            process.stdout.write(result + "\n");
        }
    }
}

solve();

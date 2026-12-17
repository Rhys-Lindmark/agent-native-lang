const fs = require('fs');

function solve() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split(/\r?\n/);
    const outputLines = [];

    for (const line of lines) {
        if (line.trim() === '') continue; // Skip empty lines as per "Each non-empty input line"

        const tokens = line.split(' ');
        
        // Check exactly three tokens
        if (tokens.length !== 3) {
            outputLines.push('ERR');
            continue;
        }

        const [F_str, T_str, D_str] = tokens;

        // Validate F and T: decimal integer from 2 to 36, no sign, no leading zeros
        function isValidBaseStr(s) {
            // Must be digits only
            if (!/^[0-9]+$/.test(s)) return false;
            // No leading zeros unless the number is just "0" (but 0 is not in range 2-36 anyway)
            if (s.length > 1 && s[0] === '0') return false;
            const val = parseInt(s, 10);
            if (isNaN(val)) return false;
            if (val < 2 || val > 36) return false;
            return true;
        }

        if (!isValidBaseStr(F_str) || !isValidBaseStr(T_str)) {
            outputLines.push('ERR');
            continue;
        }

        const F = parseInt(F_str, 10);
        const T = parseInt(T_str, 10);

        // Validate D: one or more characters, each valid digit in base F
        // Letters can be upper or lower case. a/A=10, b/B=11, ..., z/Z=35
        if (D_str.length === 0) {
            outputLines.push('ERR');
            continue;
        }

        let isValidD = true;
        for (let i = 0; i < D_str.length; i++) {
            const ch = D_str[i];
            let digitVal;
            if (ch >= '0' && ch <= '9') {
                digitVal = ch.charCodeAt(0) - '0'.charCodeAt(0);
            } else if (ch >= 'a' && ch <= 'z') {
                digitVal = 10 + (ch.charCodeAt(0) - 'a'.charCodeAt(0));
            } else if (ch >= 'A' && ch <= 'Z') {
                digitVal = 10 + (ch.charCodeAt(0) - 'A'.charCodeAt(0));
            } else {
                isValidD = false;
                break;
            }
            if (digitVal >= F) {
                isValidD = false;
                break;
            }
        }

        if (!isValidD) {
            outputLines.push('ERR');
            continue;
        }

        // Convert D from base F to BigInt value
        let value = 0n;
        for (let i = 0; i < D_str.length; i++) {
            const ch = D_str[i];
            let digitVal;
            if (ch >= '0' && ch <= '9') {
                digitVal = ch.charCodeAt(0) - '0'.charCodeAt(0);
            } else if (ch >= 'a' && ch <= 'z') {
                digitVal = 10 + (ch.charCodeAt(0) - 'a'.charCodeAt(0));
            } else if (ch >= 'A' && ch <= 'Z') {
                digitVal = 10 + (ch.charCodeAt(0) - 'A'.charCodeAt(0));
            }
            value = value * BigInt(F) + BigInt(digitVal);
        }

        // Check overflow: 2^64 or more
        const limit = 1n << 64n; // 2^64
        if (value >= limit) {
            outputLines.push('OVERFLOW');
            continue;
        }

        // Convert value to base T string with lowercase letters, no leading zeros
        if (value === 0n) {
            outputLines.push('0');
            continue;
        }

        let result = '';
        let v = value;
        const bigT = BigInt(T);
        while (v > 0n) {
            const remainder = Number(v % bigT);
            v = v / bigT;
            if (remainder < 10) {
                result = String(remainder) + result;
            } else {
                result = String.fromCharCode('a'.charCodeAt(0) + remainder - 10) + result;
            }
        }

        outputLines.push(result);
    }

    console.log(outputLines.join('\n'));
}

solve();

/// <reference types="node" />

import { stdin, stdout } from 'node:process';

function charToDigit(c: string): number {
    const code = c.charCodeAt(0);
    if (code >= 48 && code <= 57) {
        return code - 48;
    } else if (code >= 65 && code <= 90) {
        return code - 65 + 10;
    } else if (code >= 97 && code <= 122) {
        return code - 97 + 10;
    }
    return -1;
}

function isValidBase(s: string): boolean {
    if (s.length === 0 || s.length > 2) return false;
    const code = s.charCodeAt(0);
    if (code < 49 || code > 57) return false; // first digit must be 1-9
    if (s.length === 2) {
        const code2 = s.charCodeAt(1);
        if (code2 < 48 || code2 > 57) return false; // second digit must be 0-9
    }
    const base = parseInt(s, 10);
    return base >= 2 && base <= 36;
}

function isValidDigitInBase(c: string, base: number): boolean {
    const d = charToDigit(c);
    return d !== -1 && d < base;
}

function isValidDigitsInBase(s: string, base: number): boolean {
    return s.length > 0 && Array.from(s).every(c => isValidDigitInBase(c, base));
}

function parseBaseRadix(s: string): number | null {
    if (s.length === 0 || s.length > 2) return null;
    const code = s.charCodeAt(0);
    if (code < 49 || code > 57) return null;
    if (s.length === 2) {
        const code2 = s.charCodeAt(1);
        if (code2 < 48 || code2 > 57) return null;
    }
    const base = parseInt(s, 10);
    return base >= 2 && base <= 36 ? base : null;
}

function digitsToBigInt(digits: string, base: number): bigint {
    let value = 0n;
    const baseBig = BigInt(base);
    for (const c of digits) {
        value = value * baseBig + BigInt(charToDigit(c));
    }
    return value;
}

function bigIntToDigits(value: bigint, base: number): string {
    if (value === 0n) return '0';
    const digits: string[] = [];
    const baseBig = BigInt(base);
    let n = value;
    while (n > 0n) {
        const r = n % baseBig;
        n = n / baseBig;
        let digit = r.toString(16);
        if (digit.length === 1) {
            const code = digit.charCodeAt(0);
            if (code >= 48 && code <= 57) {
                digits.push(String.fromCharCode(code));
            } else {
                digits.push(String.fromCharCode(code - 32 + 32)); // Ensure lowercase
            }
        } else {
            digits.push(digit);
        }
    }
    return digits.reverse().join('');
}

function processLine(line: string): string {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length !== 3) {
        return 'ERR';
    }
    const fStr = tokens[0];
    const tStr = tokens[1];
    const dStr = tokens[2];

    const f = parseBaseRadix(fStr);
    if (f === null) {
        return 'ERR';
    }
    const t = parseBaseRadix(tStr);
    if (t === null) {
        return 'ERR';
    }

    if (!isValidDigitsInBase(dStr, f)) {
        return 'ERR';
    }

    const value = digitsToBigInt(dStr, f);
    if (value >= 2n ** 64n) {
        return 'OVERFLOW';
    }

    return bigIntToDigits(value, t);
}

function main(): void {
    let buf = '';
    stdin.setEncoding('utf8');
    stdin.on('data', (chunk: string) => {
        buf += chunk;
        let idx: number;
        while ((idx = buf.indexOf('\n')) >= 0) {
            const line = buf.slice(0, idx);
            buf = buf.slice(idx + 1);
            stdout.write(processLine(line) + '\n');
        }
    });
    stdin.on('end', () => {
        if (buf.length > 0) {
            stdout.write(processLine(buf) + '\n');
        }
        stdout.end();
    });
}

main();

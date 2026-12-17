import * as readline from 'readline';

const DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz";

function isValidBaseToken(s: string): boolean {
    if (s.length === 0) return false;
    // Must be decimal digits only, no sign, no leading zeros unless it's just "0" but bases are 2-36 so "0" is invalid base anyway
    for (let i = 0; i < s.length; i++) {
        const c = s[i];
        if (c < '0' || c > '9') return false;
    }
    // Check for leading zeros: if length > 1 and starts with '0', invalid
    if (s.length > 1 && s[0] === '0') return false;
    
    const num = parseInt(s, 10);
    if (num < 2 || num > 36) return false;
    
    return true;
}

function parseDigit(c: string, base: number): number | null {
    let val: number;
    if (c >= '0' && c <= '9') {
        val = c.charCodeAt(0) - '0'.charCodeAt(0);
    } else if (c >= 'a' && c <= 'z') {
        val = c.charCodeAt(0) - 'a'.charCodeAt(0) + 10;
    } else if (c >= 'A' && c <= 'Z') {
        val = c.charCodeAt(0) - 'A'.charCodeAt(0) + 10;
    } else {
        return null;
    }
    if (val >= base) return null;
    return val;
}

function convertNumber(dStr: string, fromBase: number, toBase: number): string | null {
    // dStr is guaranteed non-empty here
    
    // First, validate all digits and check for overflow while parsing
    // We'll compute the value in BigInt to handle up to 2^64 easily
    let value = 0n;
    const maxVal = (1n << 64n); // 2^64
    
    for (let i = 0; i < dStr.length; i++) {
        const digitVal = parseDigit(dStr[i], fromBase);
        if (digitVal === null) {
            return null; // Invalid digit -> ERR
        }
        
        // value = value * fromBase + digitVal
        value = value * BigInt(fromBase) + BigInt(digitVal);
        
        // Early overflow check: if value >= 2^64, we can stop checking further digits for validity?
        // No, the problem says: "If any digit of D is invalid, print `ERR` even if the value would be 2^64 or more."
        // So we must continue validating all digits even after detecting overflow.
        // But we don't need to keep computing the exact value if it's already huge, 
        // except that we still need to verify remaining digits are valid.
        // Actually, once value >= 2^64, we know it's OVERFLOW (if all digits are valid).
        // Let's track a flag.
    }
    
    // If we get here, all digits were valid.
    if (value >= maxVal) {
        return "OVERFLOW";
    }
    
    // Convert value to target base
    if (value === 0n) {
        return "0";
    }
    
    let result = "";
    let v = value;
    const tb = BigInt(toBase);
    
    while (v > 0n) {
        const remainder = Number(v % tb);
        result = DIGITS[remainder] + result;
        v = v / tb;
    }
    
    return result;
}

function processLine(line: string): void {
    // Split by single spaces
    const tokens = line.split(' ');
    
    // Exactly three tokens required
    if (tokens.length !== 3) {
        console.log("ERR");
        return;
    }
    
    const [fStr, tStr, dStr] = tokens;
    
    // Check F and T first
    if (!isValidBaseToken(fStr) || !isValidBaseToken(tStr)) {
        console.log("ERR");
        return;
    }
    
    const fromBase = parseInt(fStr, 10);
    const toBase = parseInt(tStr, 10);
    
    // D must be one or more digits
    if (dStr.length === 0) {
        console.log("ERR");
        return;
    }
    
    const result = convertNumber(dStr, fromBase, toBase);
    
    if (result === null) {
        console.log("ERR");
    } else {
        console.log(result);
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    processLine(line);
});

rl.on('close', () => {
    process.exit(0);
});

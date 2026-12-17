import * as readline from 'readline';

const DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz";

function charToValue(c: string): number {
    const lower = c.toLowerCase();
    const index = DIGITS.indexOf(lower);
    if (index === -1) return -1;
    return index;
}

function isValidBaseToken(token: string): boolean {
    // Must be a decimal integer from 2 to 36, no sign, no leading zeros.
    // So it must consist only of digits, not start with '0' unless it is exactly "0" (but 0 is not in [2,36]),
    // and the numeric value must be between 2 and 36 inclusive.
    if (token.length === 0) return false;
    
    // Check all characters are digits
    for (let i = 0; i < token.length; i++) {
        const c = token[i];
        if (c < '0' || c > '9') return false;
    }
    
    // No leading zeros: if length > 1, first char cannot be '0'
    if (token.length > 1 && token[0] === '0') return false;
    
    const num = parseInt(token, 10);
    if (isNaN(num)) return false;
    if (num < 2 || num > 36) return false;
    
    return true;
}

function convertBase(d: string, fromBase: number, toBase: number): string | null {
    // Validate each digit in d against fromBase
    let value = 0n;
    const maxU64 = 1n << 64n;
    
    for (let i = 0; i < d.length; i++) {
        const c = d[i];
        const val = charToValue(c);
        if (val === -1 || val >= fromBase) {
            return null; // Invalid digit -> ERR
        }
        value = value * BigInt(fromBase) + BigInt(val);
        
        // Early overflow check? The problem says if value >= 2^64 print OVERFLOW.
        // But we must also check that all digits are valid first.
        // We can continue accumulating but cap or just keep going since BigInt handles big numbers.
        // However, if it exceeds 2^64, we still need to validate remaining digits for ERR vs OVERFLOW priority.
        // Actually, the rule is: Check F and T before D. If any digit of D is invalid, print ERR even if value would be >= 2^64.
        // This implies we must validate ALL digits of D first, then check overflow.
    }
    
    // Now check overflow
    if (value >= maxU64) {
        return "OVERFLOW";
    }
    
    // Convert to target base
    if (value === 0n) {
        return "0";
    }
    
    let result = "";
    let current = value;
    const b = BigInt(toBase);
    
    while (current > 0n) {
        const remainder = current % b;
        result = DIGITS[Number(remainder)] + result;
        current = current / b;
    }
    
    return result;
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    for await (const line of rl) {
        // Each non-empty input line is processed. Empty lines are ignored? 
        // Task says "Each non-empty input line". So skip empty lines.
        if (line.trim().length === 0) {
            continue;
        }
        
        const tokens = line.split(' ');
        
        // A line that does not have exactly three tokens prints ERR.
        if (tokens.length !== 3) {
            console.log("ERR");
            continue;
        }
        
        const [fStr, tStr, dStr] = tokens;
        
        // Check F and T validity
        if (!isValidBaseToken(fStr) || !isValidBaseToken(tStr)) {
            console.log("ERR");
            continue;
        }
        
        const f = parseInt(fStr, 10);
        const t = parseInt(tStr, 10);
        
        // D must be one or more digits.
        if (dStr.length === 0) {
            console.log("ERR");
            continue;
        }
        
        const result = convertBase(dStr, f, t);
        
        if (result === null) {
            console.log("ERR");
        } else {
            console.log(result);
        }
    }
    
    process.exit(0);
}

main().catch(() => {
    process.exit(0);
});

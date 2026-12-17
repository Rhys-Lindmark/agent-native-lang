const fs = require('fs');

function gcd(a, b) {
    a = BigInt(a < 0 ? -a : a);
    b = BigInt(b < 0 ? -b : b);
    while (b > 0n) {
        a %= b;
        [a, b] = [b, a];
    }
    return a;
}

function solve() {
    let input = '';
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        // Handle empty input stream
    }

    // Split by newline characters. 
    // We must preserve empty lines to count line numbers correctly.
    const allLines = input.split(/\r?\n/);

    // If the input ends with a newline, the split creates a trailing empty string.
    // According to standard line counting, a final trailing newline doesn't 
    // create an additional empty line at the end of the file.
    if (input.length > 0 && (input.endsWith('\n') || input.endsWith('\r'))) {
        allLines.pop();
    }

    const numbers = [];
    let currentSum = 0n;

    for (let i = 0; i < allLines.length; i++) {
        const line = allLines[i];
        const lineNum = i + 1;

        if (line === '') continue;

        // Validation: optional '-', followed by one or more digits.
        // No spaces, no plus signs, no decimals.
        if (!/^-?\d+$/.test(line)) {
            process.stdout.write(`ERR ${lineNum}\n`);
            return;
        }

        // Range check: -1,000,000,000 <= v <= 1,000,000,000
        // Note: parseInt can handle these values safely.
        const val = parseInt(line, 10);
        if (val < -1000000000 || val > 1000000000) {
            process.stdout.write(`ERR ${lineNum}\n`);
            return;
        }

        numbers.push(val);
        currentSum += BigInt(val);
    }

    if (numbers.length === 0) {
        process.stdout.write(`EMPTY\n`);
        return;
    }

    // Sort ascending for min, max, and median
    numbers.sort((a, b) => a - b);

    const min = numbers[0];
    const max = numbers[numbers.length - 1];
    const median = numbers[Math.floor((numbers.length - 1) / 2)];

    // Mean as reduced fraction p/q
    let p = currentSum;
    let q = BigInt(numbers.length);
    
    const common = gcd(p, q);
    
    p /= common;
    q /= common;

    process.stdout.write(`sum ${p}\n`);
    process.stdout.write(`min ${min} max ${max}\n`);
    process.stdout.write(`median ${median}\n`);
    process.stdout.write(`mean ${p}/${q}\n`);
}

solve();

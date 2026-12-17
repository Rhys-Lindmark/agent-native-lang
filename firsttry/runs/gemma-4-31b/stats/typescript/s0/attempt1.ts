import * as fs from 'node:fs';

/**
 * GCD for reducing the mean fraction
 */
function gcd(a: bigint, b: bigint): bigint {
    a = a < 0n ? -a : a;
    b = b < 0n ? -b : b;
    while (b > 0n) {
        a %= b;
        [a, b] = [b, a];
    }
    return a;
}

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    // Handle the case where split creates an extra empty string at the end 
    // if the file ends with a newline.
    if (input.endsWith('\n') || input.endsWith('\r\n')) {
        lines.pop();
    }

    const numbers: number[] = [];
    let lineCount = 0;

    for (let i = 0; i < lines.length; i++) {
        lineCount++;
        const line = lines[i];

        if (line === "") {
            continue;
        }

        // Validate: optional minus, then one or more digits, nothing else.
        if (!/^-?\d+$/.test(line)) {
            process.stdout.write(`ERR ${lineCount}\n`);
            return;
        }

        const val = parseInt(line, 10);
        if (isNaN(val) || val < -1000000000 || val > 1000000000) {
            process.stdout.write(`ERR ${lineCount}\n`);
            return;
        }
        numbers.push(val);
    }

    if (numbers.length === 0) {
        process.stdout.write(`EMPTY\n`);
        return;
    }

    // Sort numbers for median and min/max
    numbers.sort((a, b) => a - b);

    const count = numbers.length;
    const sum = numbers.reduce((acc, curr) => acc + curr, 0);
    const min = numbers[0];
    const max = numbers[count - 1];
    const median = numbers[Math.floor((count - 1) / 2)];

    // Mean as reduced fraction
    let p = BigInt(sum);
    let q = BigInt(count);
    const common = gcd(p, q);
    p /= common;
    q /= common;

    // Ensure q is positive
    if (q < 0n) {
        p = -p;
        q = -q;
    }

    process.stdout.write(`sum ${sum}\n`);
    process.stdout.write(`min ${min} max ${max}\n`);
    process.stdout.write(`median ${median}\n`);
    process.stdout.write(`mean ${p}/${q}\n`);
}

solve();

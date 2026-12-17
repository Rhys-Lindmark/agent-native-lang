import * as fs from 'node:fs';

/**
 * Computes the greatest common divisor of two numbers.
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
    let input: string;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        input = '';
    }

    const lines = input.split(/\r?\n/);
    // Handle the case where the last line may lack a newline (split creates an extra empty element if it ends with \n)
    if (input.endsWith('\n')) {
        lines.pop();
    }

    const numbers: number[] = [];
    let sum = 0n;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const lineNum = i + 1;

        if (line === '') {
            continue;
        }

        // Validate: optional '-', then one or more digits. No spaces, no '+'.
        if (!/^-?\d+$/.test(line)) {
            process.stdout.write(`ERR ${lineNum}\n`);
            return;
        }

        const val = parseInt(line, 10);
        if (isNaN(val) || val < -1000000000 || val > 1000000000) {
            process.stdout.write(`ERR ${lineNum}\n`);
            return;
        }

        numbers.push(val);
        sum += BigInt(val);
    }

    if (numbers.length === 0) {
        process.stdout.write(`EMPTY\n`);
        return;
    }

    // Statistics
    numbers.sort((a, b) => a - b);
    const min = numbers[0];
    const max = numbers[numbers.length - 1];
    const median = numbers[Math.floor((numbers.length - 1) / 2)];

    // Mean as reduced fraction
    const count = BigInt(numbers.length);
    const common = gcd(sum, count);
    const p = sum / common;
    const q = count / common;

    // Ensure q is positive
    const finalP = q < 0n ? -p : p;
    const finalQ = q < 0n ? -q : q;

    process.stdout.write(`sum ${sum}\n`);
    process.stdout.write(`min ${min} max ${max}\n`);
    process.stdout.write(`median ${median}\n`);
    process.stdout.write(`mean ${finalP}/${finalQ}\n`);
}

solve();

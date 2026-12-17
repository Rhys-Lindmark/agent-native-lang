"use strict";

const fs = require('fs');

/**
 * Calculates the Greatest Common Divisor of two numbers.
 */
function gcd(a, b) {
    a = Math.abs(a);
    b = Math.abs(b);
    while (b) {
        a %= b;
        [a, b] = [b, a];
    }
    return a;
}

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    // Handle the case where split() adds an extra element if the file ends with a newline
    // But the task says "the last line may lack its newline", and we count every line.
    // If the file ends with \n, the split result has an empty string at the end.
    // However, standard behavior for "lines" in these tasks usually treats the 
    // trailing newline as a terminator, not a separator for a final empty line.
    // To be safe, if the input ends with a newline, we ignore the final empty string 
    // created by split.
    if (input.endsWith('\n')) {
        lines.pop();
    }

    const numbers = [];
    let sum = 0;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const lineNum = i + 1;

        if (line === "") {
            continue;
        }

        // Validate: optional '-' followed by one or more digits
        const regex = /^-?\d+$/;
        if (!regex.test(line)) {
            process.stdout.write(`ERR ${lineNum}\n`);
            return;
        }

        const val = parseInt(line, 10);
        if (val < -1000000000 || val > 1000000000) {
            process.stdout.write(`ERR ${lineNum}\n`);
            return;
        }

        numbers.push(val);
        sum += val;
    }

    if (numbers.length === 0) {
        process.stdout.write(`EMPTY\n`);
        return;
    }

    numbers.sort((a, b) => a - b);

    const min = numbers[0];
    const max = numbers[numbers.length - 1];
    const median = numbers[Math.floor((numbers.length - 1) / 2)];
    
    const count = numbers.length;
    const common = gcd(sum, count);
    const p = sum / common;
    const q = count / common;

    process.stdout.write(`sum ${sum}\n`);
    process.stdout.write(`min ${min} max ${max}\n`);
    process.stdout.write(`median ${median}\n`);
    process.stdout.write(`mean ${p}/${q}\n`);
}

solve();

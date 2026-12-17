const fs = require('fs');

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
    let input = '';
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        // Handle empty input stream
    }

    const lines = input.split(/\r?\n/);
    // If the input ends with a newline, split creates an extra empty element.
    // However, the task says "The last line may lack its newline", 
    // and we must count every line including empty ones.
    // If the file ends with a newline, that last empty string is technically a line.
    // But usually, in these competitive tasks, a trailing newline doesn't create a new "line" 
    // unless there's content after it. Let's handle the split carefully.
    
    // Standard behavior: split by newline. If the last character is \n, 
    // the last element of the array is an empty string.
    // To match "counting every line", we process exactly what split gives, 
    // but we must be careful not to count a final empty string created by a trailing newline 
    // if the problem considers the trailing newline as a terminator, not a separator.
    // Given the "at most 100000 lines" and "last line may lack its newline", 
    // the most robust way to count lines in Node is to count the occurrences of \n.
    
    // Re-evaluating: Let's use a more precise way to split and count.
    const allLines = input.match(/\r?\n/g) ? 
        input.split(/\r?\n/) : 
        [input];

    // If the input ends with \n, the last element of split is empty.
    // Usually, if a file ends with \n, it's considered to have N lines, not N+1.
    if (input.endsWith('\n') || input.endsWith('\r')) {
        allLines.pop();
    }

    const numbers = [];
    let currentSum = 0n;

    for (let i = 0; i < allLines.length; i++) {
        const line = allLines[i];
        const lineNum = i + 1;

        if (line === '') continue;

        // Validation: optional '-', followed by one or more digits.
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
        currentSum += BigInt(val);
    }

    if (numbers.length === 0) {
        process.stdout.write(`EMPTY\n`);
        return;
    }

    numbers.sort((a, b) => a - b);

    const min = numbers[0];
    const max = numbers[numbers.length - 1];
    const median = numbers[Math.floor((numbers.length - 1) / 2)];

    // Mean as reduced fraction p/q
    let p = currentSum;
    let q = BigInt(numbers.length);
    
    const common = gcd(Number(p), Number(q)); // p and q are within safe range for GCD
    const commonBig = BigInt(common);
    
    p /= commonBig;
    q /= commonBig;

    process.stdout.write(`sum ${p}\n`);
    process.stdout.write(`min ${min} max ${max}\n`);
    process.stdout.write(`median ${median}\n`);
    process.stdout.write(`mean ${p}/${q}\n`);
}

solve();

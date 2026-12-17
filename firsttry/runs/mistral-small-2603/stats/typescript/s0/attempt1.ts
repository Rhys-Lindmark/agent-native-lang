import * as fs from 'node:fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split(/\r?\n/);
    const numbers: number[] = [];
    let errorLine = 0;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        if (line === '') continue;

        const num = parseInt(line, 10);
        if (isNaN(num) || line !== num.toString()) {
            errorLine = i + 1;
            break;
        }

        if (num < -1000000000 || num > 1000000000) {
            errorLine = i + 1;
            break;
        }

        numbers.push(num);
    }

    if (errorLine > 0) {
        console.log(`ERR ${errorLine}`);
        process.exit(0);
    }

    if (numbers.length === 0) {
        console.log('EMPTY');
        process.exit(0);
    }

    numbers.sort((a, b) => a - b);
    const count = numbers.length;

    // Sum
    const sum = numbers.reduce((acc, val) => acc + val, 0);

    // Min and Max
    const min = numbers[0];
    const max = numbers[count - 1];

    // Median
    const median = numbers[Math.floor((count - 1) / 2)];

    // Mean as reduced fraction
    const sumAbs = Math.abs(sum);
    const gcd = (a: number, b: number): number => {
        while (b !== 0) {
            const temp = b;
            b = a % b;
            a = temp;
        }
        return a;
    };
    const commonDivisor = gcd(sumAbs, count);
    const p = sum / commonDivisor;
    const q = count / commonDivisor;

    console.log(`sum ${sum}`);
    console.log(`min ${min} max ${max}`);
    console.log(`median ${median}`);
    console.log(`mean ${p}/${q}`);
}

main();

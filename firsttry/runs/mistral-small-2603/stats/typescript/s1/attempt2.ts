import { stdin, stdout } from 'node:process';

function gcd(a: bigint, b: bigint): bigint {
    while (b !== 0n) {
        const temp = b;
        b = a % b;
        a = temp;
    }
    return a;
}

function reduceFraction(numerator: bigint, denominator: bigint): [bigint, bigint] {
    if (denominator === 0n) return [0n, 1n];
    const commonDivisor = gcd(numerator < 0 ? -numerator : numerator, denominator);
    return [numerator / commonDivisor, denominator / commonDivisor];
}

function parseInteger(line: string): bigint | null {
    const trimmed = line.trim();
    if (trimmed === '') return null;

    let sign = 1n;
    let start = 0;

    if (trimmed[0] === '-') {
        sign = -1n;
        start = 1;
    }

    if (start >= trimmed.length) return null;

    if (trimmed[start] === '0' && start + 1 < trimmed.length) {
        return null;
    }

    for (let i = start; i < trimmed.length; i++) {
        if (trimmed[i] < '0' || trimmed[i] > '9') {
            return null;
        }
    }

    const numStr = trimmed.slice(start);
    if (numStr.length > 10) return null;

    const num = BigInt(numStr);
    if (num > 1000000000n) return null;

    return sign * num;
}

async function main() {
    const lines: string[] = [];
    let lineCount = 0;
    let invalidLine = 0;
    let numbers: bigint[] = [];

    for await (const chunk of stdin) {
        const str = chunk.toString();
        let lastIndex = 0;
        for (let i = 0; i <= str.length; i++) {
            if (i === str.length || str[i] === '\n') {
                const line = str.slice(lastIndex, i);
                lines.push(line);
                lastIndex = i + 1;
                lineCount++;

                if (invalidLine === 0) {
                    const num = parseInteger(line);
                    if (num === null) {
                        if (line.trim() !== '') { // Only count as invalid if not empty
                            invalidLine = lineCount;
                        }
                    } else {
                        numbers.push(num);
                    }
                }
            }
        }
    }

    if (invalidLine > 0) {
        stdout.write(`ERR ${invalidLine}\n`);
    } else if (numbers.length === 0) {
        stdout.write('EMPTY\n');
    } else {
        let sum = 0n;
        let min = numbers[0];
        let max = numbers[0];

        for (const num of numbers) {
            sum += num;
            if (num < min) min = num;
            if (num > max) max = num;
        }

        numbers.sort((a, b) => a < b ? -1 : a > b ? 1 : 0);
        const median = numbers[(numbers.length - 1) / 2];

        const [numerator, denominator] = reduceFraction(sum, BigInt(numbers.length));

        stdout.write(`sum ${sum}\n`);
        stdout.write(`min ${min} max ${max}\n`);
        stdout.write(`median ${median}\n`);
        stdout.write(`mean ${numerator}/${denominator}\n`);
    }
}

main().catch(err => {
    console.error(err);
    process.exit(1);
});

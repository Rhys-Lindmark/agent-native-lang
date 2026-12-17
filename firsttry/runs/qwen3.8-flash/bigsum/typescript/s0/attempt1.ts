import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split(/\r?\n/);

    let sum = 0n;
    let currentPrefixSum = 0n;
    let maxPrefixSum = 0n;

    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '') {
            continue;
        }
        try {
            const x = BigInt(trimmed);
            sum += x;
            currentPrefixSum += x;
            if (currentPrefixSum > maxPrefixSum) {
                maxPrefixSum = currentPrefixSum;
            }
        } catch (e) {
            // According to the problem statement, each integer x satisfies |x| <= 10^18.
            // We assume valid input format except for blank lines which are ignored.
            // If there's an invalid token, we could print ERR, but the spec says "Read integers".
            // Let's stick to processing valid integers. If parsing fails, it might be good practice
            // to handle it, but given the constraints and typical competitive programming style,
            // we assume inputs are well-formed integers or blank lines.
            // However, to be safe against unexpected non-integer tokens causing crashes:
            process.stdout.write("ERR\n");
            process.exit(0);
        }
    }

    process.stdout.write(`${sum.toString()}\n${maxPrefixSum.toString()}\n`);
}

main();

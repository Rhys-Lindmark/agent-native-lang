import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split(/\r?\n/);

    let sum: bigint = 0n;
    let currentPrefixSum: bigint = 0n;
    let maxPrefixSum: bigint = 0n;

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
        } catch {
            // Ignore invalid integers or handle silently as per typical competitive programming assumptions
            // The problem states "Read integers", implying valid input. 
            // If strict error handling is needed, we might print ERR, but the prompt says "always exit with status 0".
            // Let's assume valid input as per constraints.
        }
    }

    console.log(sum.toString());
    console.log(maxPrefixSum.toString());
}

main();

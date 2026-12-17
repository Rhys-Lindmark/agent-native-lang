import * as fs from 'node:fs';

/**
 * The problem requires exact sums for values up to 10^18 with 100,000 entries.
 * This can reach 10^23, which exceeds the safe integer limit of Number (2^53 - 1)
 * and the capacity of a 64-bit signed integer (approx 9 * 10^18).
 * Therefore, we must use BigInt.
 */

function solve(): void {
    try {
        // Read the entire input from stdin. 
        // Since the input size is at most 100,000 lines of ~20 chars, 
        // it fits comfortably in memory (~2MB).
        const input = fs.readFileSync(0, 'utf8');
        const lines = input.split(/\r?\n/);

        let totalSum = 0n;
        let maxPrefixSum = 0n;
        let currentPrefixSum = 0n;
        let hasInput = false;

        for (const line of lines) {
            const trimmed = line.trim();
            if (trimmed === '') continue;

            try {
                const val = BigInt(trimmed);
                hasInput = true;
                currentPrefixSum += val;
                if (currentPrefixSum > maxPrefixSum) {
                    maxPrefixSum = currentPrefixSum;
                }
            } catch (e) {
                // The problem implies integers, but we handle potential 
                // parsing errors gracefully just in case.
                continue;
            }
        }

        totalSum = currentPrefixSum;

        // Output the exact sum and the maximum prefix sum.
        process.stdout.write(totalSum.toString() + '\n');
        process.stdout.write(maxPrefixSum.toString() + '\n');
    } catch (err) {
        // Requirements state to exit with status 0 even after error lines.
        process.stdout.write('ERR\n');
        process.exit(0);
    }
}

solve();

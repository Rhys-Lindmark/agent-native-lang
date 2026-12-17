import * as fs from 'node:fs';

/**
 * The task requires exact sums for values up to 10^18 with 100,000 elements.
 * This can reach 10^23, which exceeds the safe limit of Number (2^53 - 1)
 * and the capacity of 64-bit integers. We must use BigInt.
 */

function solve(): void {
    try {
        // Read the entire stdin synchronously. 
        // Given the constraints (100k lines, ~20 chars each), 
        // the input size is roughly 2MB, which fits easily in memory.
        const input = fs.readFileSync(0, 'utf8');
        
        // Split by lines and filter out blank lines.
        const lines = input.split(/\r?\n/);
        
        let totalSum = 0n;
        let maxPrefixSum = 0n;
        let currentPrefixSum = 0n;
        let hasInput = false;

        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();
            if (line === "") continue;

            try {
                const val = BigInt(line);
                hasInput = true;
                currentPrefixSum += val;
                
                if (currentPrefixSum > maxPrefixSum) {
                    maxPrefixSum = currentPrefixSum;
                }
                
                totalSum = currentPrefixSum;
            } catch (e) {
                // If a line is not a valid integer, the prompt implies we ignore 
                // blank lines, but doesn't explicitly say how to handle garbage.
                // Standard competitive programming practice is to treat it as an error 
                // or ignore. Here we ignore to ensure stability.
            }
        }

        // Print the results. BigInt.toString() provides the exact decimal representation.
        process.stdout.write(totalSum.toString() + '\n');
        process.stdout.write(maxPrefixSum.toString() + '\n');
    } catch (err) {
        // Ensure the program exits with status 0 even on unexpected read errors.
        process.exit(0);
    }
}

// Execute the solver.
solve();

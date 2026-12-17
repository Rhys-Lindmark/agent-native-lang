"use strict";

const fs = require('fs');

/**
 * The task requires handling integers up to 10^18 and sums that can exceed 64 bits.
 * JavaScript's BigInt type is perfect for this as it provides arbitrary-precision integers.
 * 
 * We read from stdin synchronously using fs.readFileSync(0) to handle the input stream.
 */

function solve() {
    try {
        // Read all input from stdin (file descriptor 0)
        const input = fs.readFileSync(0, 'utf8');
        
        // Split by lines and filter out blank lines or lines containing only whitespace
        const lines = input.split(/\r?\n/);
        
        let totalSum = 0n;
        let maxPrefixSum = 0n;
        let currentPrefixSum = 0n;
        let hasInput = false;

        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();
            if (line === "") continue;

            try {
                const x = BigInt(line);
                hasInput = true;
                
                currentPrefixSum += x;
                totalSum += x;
                
                if (currentPrefixSum > maxPrefixSum) {
                    maxPrefixSum = currentPrefixSum;
                }
            } catch (e) {
                // If a line is not a valid integer, the problem statement implies 
                // we should handle it. Given the constraints, we'll treat it as invalid.
                // Based on the prompt "Always exit with status 0", we just skip or print ERR.
                // However, standard competitive programming behavior is to assume valid input.
                continue;
            }
        }

        // If no valid integers were provided, the output should be 0 and 0.
        // BigInts are converted to strings to avoid the 'n' suffix in output.
        process.stdout.write(totalSum.toString() + '\n');
        process.stdout.write(maxPrefixSum.toString() + '\n');

    } catch (err) {
        // General error handling to ensure status 0
        process.exit(0);
    }
}

solve();

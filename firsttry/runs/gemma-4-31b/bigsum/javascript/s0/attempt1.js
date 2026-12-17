"use strict";

const fs = require('fs');

/**
 * The task requires reading integers up to 10^18, which exceeds 
 * the safe integer limit of JavaScript's Number type (2^53 - 1).
 * Therefore, we must use BigInt for all calculations to ensure exact sums.
 */

function solve() {
    let input = '';
    try {
        // Read all data from stdin synchronously
        input = fs.readFileSync(0, 'utf8');
    } catch (err) {
        // Handle cases where stdin might be empty or inaccessible
    }

    // Split by lines and filter out blank entries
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
            totalSum += val;
            
            if (currentPrefixSum > maxPrefixSum) {
                maxPrefixSum = currentPrefixSum;
            }
        } catch (e) {
            // If a line is not a valid integer, the problem implies 
            // we should handle it gracefully or skip it. 
            // Given the constraints, we assume valid integers.
            continue;
        }
    }

    // If no input was provided, the problem specifies printing 0 and 0.
    // Since totalSum and maxPrefixSum are initialized to 0n, this is covered.
    process.stdout.write(totalSum.toString() + '\n' + maxPrefixSum.toString() + '\n');
}

solve();

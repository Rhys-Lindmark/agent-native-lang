const fs = require('fs');

function addBigInt(a, b) {
    return a + b;
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    let totalSum = 0n;
    let currentPrefixSum = 0n;
    let maxPrefixSum = 0n;
    
    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '') continue;
        
        try {
            const x = BigInt(trimmed);
            totalSum += x;
            currentPrefixSum += x;
            if (currentPrefixSum > maxPrefixSum) {
                maxPrefixSum = currentPrefixSum;
            }
        } catch (e) {
            // Invalid integer - but problem says each integer satisfies |x| <= 10^18
            // So we assume valid input. If not, we might need to handle it.
            // The problem doesn't specify error handling for invalid integers, 
            // so we'll just skip or assume all are valid.
        }
    }
    
    console.log(totalSum.toString());
    console.log(maxPrefixSum.toString());
}

main();

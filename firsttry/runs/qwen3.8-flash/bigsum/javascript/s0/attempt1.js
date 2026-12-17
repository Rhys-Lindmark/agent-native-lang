const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split(/\r?\n/);
    
    let sum = 0n;
    let prefixSum = 0n;
    let maxPrefix = 0n;
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line === '') continue;
        
        try {
            const x = BigInt(line);
            sum += x;
            prefixSum += x;
            if (prefixSum > maxPrefix) {
                maxPrefix = prefixSum;
            }
        } catch (e) {
            console.log('ERR');
            process.exit(0);
        }
    }
    
    console.log(sum.toString());
    console.log(maxPrefix.toString());
}

main();

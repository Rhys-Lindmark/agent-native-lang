/// <reference types="node" />

function main(): void {
    const { stdin, stdout } = process;
    let totalSum: bigint = 0n;
    let maxPrefixSum: bigint = 0n;
    let currentPrefixSum: bigint = 0n;
    let isFirstLine: boolean = true;

    stdin.setEncoding('utf8');

    stdin.on('data', (chunk: string) => {
        const lines = chunk.split('\n');

        for (const line of lines) {
            if (line.trim() === '') continue;

            const num = BigInt(line.trim());

            // Update total sum
            totalSum += num;

            // Update current prefix sum and max prefix sum
            currentPrefixSum += num;
            if (currentPrefixSum > maxPrefixSum) {
                maxPrefixSum = currentPrefixSum;
            }

            isFirstLine = false;
        }
    });

    stdin.on('end', () => {
        stdout.write(totalSum.toString() + '\n');
        stdout.write(maxPrefixSum.toString() + '\n');
    });

    stdin.on('error', (err: Error) => {
        stdout.write('ERR\n');
        process.exit(0);
    });
}

main();

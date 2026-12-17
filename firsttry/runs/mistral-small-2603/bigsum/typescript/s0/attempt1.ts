// TypeScript 5.9 program compiled with `tsc --strict --target es2022 --module nodenext`
// CommonJS module entry point for Node 22 with @types/node available
// Reads integers from stdin, one per line (ignoring blank lines), and writes exact sums to stdout.

import { stdin, stdout } from 'node:process';
import * as readline from 'node:readline';

async function main(): Promise<void> {
    let totalSum: bigint = 0n;
    let maxPrefixSum: bigint = 0n;
    let currentPrefix: bigint = 0n;

    const rl = readline.createInterface({
        input: stdin,
        crlfDelay: Infinity
    });

    for await (const line of rl) {
        const trimmed = line.trim();
        if (trimmed === '') continue;

        const num = BigInt(trimmed);
        totalSum += num;
        currentPrefix += num;
        if (currentPrefix > maxPrefixSum) {
            maxPrefixSum = currentPrefix;
        }
    }

    rl.close();

    stdout.write(totalSum.toString() + '\n');
    stdout.write(maxPrefixSum.toString() + '\n');
}

main().catch(err => {
    stdout.write('ERR\n');
    process.exit(1);
});

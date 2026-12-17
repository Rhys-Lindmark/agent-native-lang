/// <reference types="node" />

import { stdin, stdout } from 'node:process';

function main(): void {
    let k = 0;
    let lineBuffer = '';
    let isFirstLine = true;

    stdin.setEncoding('utf8');

    stdin.on('data', (chunk) => {
        lineBuffer += chunk;
    });

    stdin.on('end', () => {
        const lines = lineBuffer.split(/\r?\n/);
        if (isFirstLine) {
            isFirstLine = false;
            k = parseInt(lines[0] || '0', 10);
            if (isNaN(k) || k < 0 || k > 1000) {
                stdout.write('ERR\n');
                process.exit(0);
            }
            lines.shift(); // Remove the k line
        }

        const wordCounts = new Map<string, number>();
        const wordRegex = /[a-z0-9]+/g;

        for (const line of lines) {
            for (const wordMatch of line.toLowerCase().matchAll(wordRegex)) {
                const word = wordMatch[0];
                wordCounts.set(word, (wordCounts.get(word) || 0) + 1);
            }
        }

        const sortedWords = Array.from(wordCounts.entries())
            .sort((a, b) => {
                // Sort by count descending, then by word ascending
                if (b[1] !== a[1]) {
                    return b[1] - a[1];
                }
                return a[0] < b[0] ? -1 : 1;
            });

        const result = sortedWords.slice(0, k);
        for (const [word, count] of result) {
            stdout.write(`${word} ${count}\n`);
        }
    });
}

main();

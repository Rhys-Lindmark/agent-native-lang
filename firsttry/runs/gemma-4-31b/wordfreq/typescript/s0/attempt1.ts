import * as fs from 'node:fs';

/**
 * Task: Print the k most frequent words in a text.
 * Constraints: 
 * - Word: maximal run of [a-z0-9] (case-insensitive).
 * - Order: Count descending, then word ascending (byte order).
 * - Output: Up to k lines of "word count".
 */

function solve(): void {
    try {
        // Read all input from stdin
        const input = fs.readFileSync(0, 'utf8');
        if (!input) return;

        // Split into lines to separate k from the text
        const lines = input.split(/\r?\n/);
        if (lines.length === 0) return;

        const kStr = lines[0].trim();
        if (kStr === "") return;
        
        const k = parseInt(kStr, 10);
        if (isNaN(k)) {
            process.stdout.write("ERR\n");
            process.exit(0);
        }

        if (k <= 0) return;

        // Join the rest of the lines as the text body
        const text = lines.slice(1).join('\n');

        // Regular expression for [a-z0-9]
        // We convert to lowercase first to handle A-Z -> a-z
        const words = text.toLowerCase().match(/[a-z0-9]+/g);

        if (!words) return;

        // Count frequencies
        const freqMap = new Map<string, number>();
        for (const word of words) {
            freqMap.set(word, (freqMap.get(word) || 0) + 1);
        }

        // Convert map to array for sorting
        const sortedWords = Array.from(freqMap.entries()).sort((a, b) => {
            // Primary sort: count descending
            if (b[1] !== a[1]) {
                return b[1] - a[1];
            }
            // Secondary sort: word ascending (byte order)
            if (a[0] < b[0]) return -1;
            if (a[0] > b[0]) return 1;
            return 0;
        });

        // Print up to k results
        const limit = Math.min(k, sortedWords.length);
        for (let i = 0; i < limit; i++) {
            const [word, count] = sortedWords[i];
            process.stdout.write(`${word} ${count}\n`);
        }
    } catch (err) {
        // The prompt requires exiting with status 0 even on error
        process.stdout.write("ERR\n");
        process.exit(0);
    }
}

solve();

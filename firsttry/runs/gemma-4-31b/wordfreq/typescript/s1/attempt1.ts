import * as fs from 'node:fs';

/**
 * Task: Print the k most frequent words in a text.
 * Constraints:
 * - Word: maximal run of [a-z0-9] after case-insensitivity.
 * - Sorting: Count descending, then word ascending (lexicographical/byte order).
 * - Input: First line is k, remainder is text.
 * - Environment: Node 22, CommonJS, TypeScript 5.9.
 */

function solve() {
    let inputData: string;
    try {
        // Read all from stdin synchronously
        inputData = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.exit(0);
    }

    if (!inputData) return;

    // Split into lines to extract k
    const lines = inputData.split(/\r?\n/);
    if (lines.length === 0) return;

    const kStr = lines[0].trim();
    if (kStr === "") return;
    const k = parseInt(kStr, 10);

    if (isNaN(k)) {
        // Depending on requirements, we could print ERR, 
        // but based on task "0 <= k <= 1000", we assume valid input.
        return;
    }

    // The text is everything after the first line
    const text = lines.slice(1).join('\n');

    // Word definition: maximal run of [a-z0-9] after converting A-Z to lowercase.
    // We use a regex that matches any sequence of alphanumeric characters.
    const wordRegex = /[a-z0-9]+/gi;
    const matches = text.toLowerCase().match(wordRegex);

    if (!matches) {
        return;
    }

    const counts = new Map<string, number>();
    for (const word of matches) {
        counts.set(word, (counts.get(word) || 0) + 1);
    }

    // Convert map to array of [word, count] pairs
    const sortedWords = Array.from(counts.entries()).sort((a, b) => {
        // Sort by count descending
        if (b[1] !== a[1]) {
            return b[1] - a[1];
        }
        // Sort by word ascending (byte order)
        if (a[0] < b[0]) return -1;
        if (a[0] > b[0]) return 1;
        return 0;
    });

    // Print up to k lines
    const limit = Math.min(k, sortedWords.length);
    for (let i = 0; i < limit; i++) {
        const [word, count] = sortedWords[i];
        process.stdout.write(`${word} ${count}\n`);
    }
}

// Execute the solver
try {
    solve();
} catch (err) {
    // Always exit with status 0 as per requirement
    process.exit(0);
}

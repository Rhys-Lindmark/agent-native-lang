"use strict";

const fs = require('fs');

/**
 * The task requires reading from stdin, processing text to find the k most frequent words,
 * and printing them in descending order of frequency, then ascending order of the word.
 */
function solve() {
    let input;
    try {
        // Read all input from stdin synchronously
        input = fs.readFileSync(0, 'utf8');
    } catch (err) {
        process.exit(0);
    }

    if (!input) return;

    // Split input into lines to separate k from the text
    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    // The first line is k
    const kStr = lines[0].trim();
    if (kStr === "") return;
    const k = parseInt(kStr, 10);

    if (isNaN(k) || k < 0) {
        // While the prompt says 0 <= k <= 1000, we handle invalid k gracefully
        return;
    }

    if (k === 0) return;

    // Join the rest of the lines back into a single string
    const text = lines.slice(1).join('\n');

    // A word is a maximal run of characters in [a-z0-9] after converting A-Z to lowercase.
    // We replace everything not in [a-zA-Z0-9] with a space, then split.
    const words = text
        .toLowerCase()
        .replace(/[^a-z0-9]/g, ' ')
        .split(/\s+/);

    const freqMap = new Map();
    for (const word of words) {
        if (word.length > 0) {
            freqMap.set(word, (freqMap.get(word) || 0) + 1);
        }
    }

    // Convert map to array of [word, count] pairs
    const sortedWords = Array.from(freqMap.entries());

    // Sort criteria: 
    // 1. Count descending
    // 2. Word ascending (lexicographical byte order)
    sortedWords.sort((a, b) => {
        if (b[1] !== a[1]) {
            return b[1] - a[1];
        }
        if (a[0] < b[0]) return -1;
        if (a[0] > b[0]) return 1;
        return 0;
    });

    // Print up to k lines
    const limit = Math.min(k, sortedWords.length);
    for (let i = 0; i < limit; i++) {
        process.stdout.write(`${sortedWords[i][0]} ${sortedWords[i][1]}\n`);
    }
}

solve();

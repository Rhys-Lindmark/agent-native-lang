"use strict";

const fs = require('fs');

/**
 * The task requires reading from stdin, processing a text to find the 
 * k most frequent words, and printing them sorted by frequency (desc) 
 * and then lexicographically (asc).
 */

function solve() {
    let input;
    try {
        // Read all content from stdin
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.exit(0);
    }

    if (!input) return;

    // Split input into lines to extract k
    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    const kStr = lines[0].trim();
    if (kStr === "") return;
    
    const k = parseInt(kStr, 10);
    if (isNaN(k)) return;

    // The rest of the input is the text
    // Join back lines from index 1 to handle multi-line text
    const text = lines.slice(1).join('\n');

    // Word definition: maximal run of [a-z0-9] after converting A-Z to lowercase.
    // We convert the whole text to lowercase first.
    const lowerText = text.toLowerCase();
    
    // Regex [a-z0-9]+ finds sequences of alphanumeric characters.
    const words = lowerText.match(/[a-z0-9]+/g);

    if (!words) {
        // If k > 0 but no words found, we print nothing.
        process.exit(0);
    }

    // Count frequencies
    const freqMap = {};
    for (const word of words) {
        freqMap[word] = (freqMap[word] || 0) + 1;
    }

    // Convert map to array of [word, count] pairs
    const sortedWords = Object.entries(freqMap);

    // Sort criteria:
    // 1. Count descending
    // 2. Word ascending (byte order/lexicographical)
    sortedWords.sort((a, b) => {
        if (b[1] !== a[1]) {
            return b[1] - a[1];
        }
        if (a[0] < b[0]) return -1;
        if (a[0] > b[0]) return 1;
        return 0;
    });

    // Print up to k results
    const limit = Math.min(k, sortedWords.length);
    for (let i = 0; i < limit; i++) {
        process.stdout.write(`${sortedWords[i][0]} ${sortedWords[i][1]}\n`);
    }
}

solve();

'use strict';

const fs = require('fs');

function main() {
    // Read all stdin as a string
    let input;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    if (input === '') {
        // No input at all, nothing to do
        process.exit(0);
    }

    // Split into first line and the rest
    const newlineIndex = input.indexOf('\n');
    let kLine, text;
    if (newlineIndex === -1) {
        kLine = input;
        text = '';
    } else {
        kLine = input.substring(0, newlineIndex);
        text = input.substring(newlineIndex + 1);
    }

    // Parse k
    let k;
    try {
        k = parseInt(kLine.trim(), 10);
    } catch (e) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    if (isNaN(k) || k < 0 || k > 1000) {
        process.stdout.write('ERR\n');
        process.exit(0);
    }

    if (k === 0) {
        process.exit(0);
    }

    // Convert ASCII uppercase letters to lowercase
    // We'll process character by character to extract words
    const wordCounts = new Map();

    let currentWord = '';
    for (let i = 0; i < text.length; i++) {
        const ch = text[i];
        const code = ch.charCodeAt(0);

        // Check if it's an ASCII letter A-Z or a-z or digit 0-9
        let isWordChar = false;
        let lowerCh = ch;

        if (code >= 65 && code <= 90) { // A-Z
            lowerCh = String.fromCharCode(code + 32);
            isWordChar = true;
        } else if (code >= 97 && code <= 122) { // a-z
            isWordChar = true;
        } else if (code >= 48 && code <= 57) { // 0-9
            isWordChar = true;
        } else {
            isWordChar = false;
        }

        if (isWordChar) {
            currentWord += lowerCh;
        } else {
            if (currentWord.length > 0) {
                wordCounts.set(currentWord, (wordCounts.get(currentWord) || 0) + 1);
                currentWord = '';
            }
        }
    }

    // Don't forget the last word if text doesn't end with a separator
    if (currentWord.length > 0) {
        wordCounts.set(currentWord, (wordCounts.get(currentWord) || 0) + 1);
    }

    // Convert to array of [word, count] pairs
    const entries = [];
    for (const [word, count] of wordCounts) {
        entries.push([word, count]);
    }

    // Sort by count descending, then by word ascending in byte order
    entries.sort((a, b) => {
        if (b[1] !== a[1]) {
            return b[1] - a[1];
        }
        // Compare by byte order: use Buffer comparison
        const bufA = Buffer.from(a[0], 'binary');
        const bufB = Buffer.from(b[0], 'binary');
        return bufA.compare(bufB);
    });

    // Output up to k lines
    const outputLines = [];
    const limit = Math.min(k, entries.length);
    for (let i = 0; i < limit; i++) {
        outputLines.push(`${entries[i][0]} ${entries[i][1]}`);
    }

    if (outputLines.length > 0) {
        process.stdout.write(outputLines.join('\n') + '\n');
    }

    process.exit(0);
}

main();

const fs = require('fs');

function main() {
    let data;
    try {
        data = fs.readFileSync('/dev/stdin', 'utf8');
    } catch (e) {
        console.log('ERR');
        process.exit(0);
    }

    const lines = data.split('\n');
    
    // First line is k
    if (lines.length === 0 || lines[0].trim() === '') {
        // If no input or empty first line, treat as error? 
        // The problem says "the first line is k", so if it's missing/empty, it might be invalid.
        // But let's assume valid input per spec. If k line is empty, parseInt will return NaN.
        console.log('ERR');
        process.exit(0);
    }

    const kStr = lines[0];
    const k = parseInt(kStr, 10);

    if (isNaN(k) || k < 0 || k > 1000) {
        console.log('ERR');
        process.exit(0);
    }

    // Rest of the lines form the text
    const textLines = lines.slice(1);
    const text = textLines.join('\n');

    // Convert to lowercase
    const lowerText = text.toLowerCase();

    // Extract words: maximal runs of [a-z0-9]
    const wordRegex = /[a-z0-9]+/g;
    const words = lowerText.match(wordRegex) || [];

    // Count frequencies
    const freqMap = new Map();
    for (const word of words) {
        freqMap.set(word, (freqMap.get(word) || 0) + 1);
    }

    // Convert to array of [word, count] pairs
    const entries = Array.from(freqMap.entries());

    // Sort by count descending, then by word ascending (byte order)
    entries.sort((a, b) => {
        if (b[1] !== a[1]) {
            return b[1] - a[1];
        }
        // Compare words in byte order (lexicographic for ASCII strings)
        if (a[0] < b[0]) return -1;
        if (a[0] > b[0]) return 1;
        return 0;
    });

    // Print up to k lines
    const limit = Math.min(k, entries.length);
    for (let i = 0; i < limit; i++) {
        console.log(`${entries[i][0]} ${entries[i][1]}`);
    }

    process.exit(0);
}

main();

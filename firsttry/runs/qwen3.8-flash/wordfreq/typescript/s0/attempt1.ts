import * as fs from 'fs';

function main(): void {
    let input: string;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.stdout.write('ERR\n');
        return;
    }

    // Split into lines. The first line is k, the rest is text.
    const newlineIndex = input.indexOf('\n');
    let kStr: string;
    let text: string;

    if (newlineIndex === -1) {
        // Only one line or empty
        kStr = input;
        text = '';
    } else {
        kStr = input.substring(0, newlineIndex);
        text = input.substring(newlineIndex + 1);
    }

    let k: number;
    try {
        k = parseInt(kStr.trim(), 10);
        if (isNaN(k)) {
            process.stdout.write('ERR\n');
            return;
        }
    } catch (e) {
        process.stdout.write('ERR\n');
        return;
    }

    if (k < 0 || k > 1000) {
        process.stdout.write('ERR\n');
        return;
    }

    // Convert ASCII uppercase to lowercase and extract words
    // A word is a maximal run of characters in [a-z0-9] after converting A-Z to lowercase
    // Every other character separates words
    
    // We'll build the lowercase version of text and then split by non-alphanumeric chars
    let lowerText = '';
    for (let i = 0; i < text.length; i++) {
        const c = text.charCodeAt(i);
        if (c >= 65 && c <= 90) {
            // A-Z -> a-z
            lowerText += String.fromCharCode(c + 32);
        } else if ((c >= 97 && c <= 122) || (c >= 48 && c <= 57)) {
            // a-z or 0-9
            lowerText += text[i];
        } else {
            // separator
            lowerText += '\u0000'; // Use null char as separator marker
        }
    }

    // Now split by null char and filter out empty strings
    const words: string[] = [];
    let currentWord = '';
    for (let i = 0; i < lowerText.length; i++) {
        if (lowerText[i] === '\u0000') {
            if (currentWord.length > 0) {
                words.push(currentWord);
                currentWord = '';
            }
        } else {
            currentWord += lowerText[i];
        }
    }
    if (currentWord.length > 0) {
        words.push(currentWord);
    }

    // Count frequencies
    const freqMap = new Map<string, number>();
    for (const word of words) {
        freqMap.set(word, (freqMap.get(word) || 0) + 1);
    }

    // Convert to array of [word, count] pairs
    const entries: Array<[string, number]> = [];
    for (const [word, count] of freqMap.entries()) {
        entries.push([word, count]);
    }

    // Sort by count descending, then by word ascending (byte order)
    entries.sort((a, b) => {
        if (b[1] !== a[1]) {
            return b[1] - a[1];
        }
        // Compare bytes: since we only have [a-z0-9], charCodeAt comparison works for byte order
        // But to be safe with potential non-ASCII in original that got filtered, our words are pure [a-z0-9]
        // So simple lexicographic comparison matches byte order
        if (a[0] < b[0]) return -1;
        if (a[0] > b[0]) return 1;
        return 0;
    });

    // Print up to k results
    const outputLines: string[] = [];
    const limit = Math.min(k, entries.length);
    for (let i = 0; i < limit; i++) {
        outputLines.push(`${entries[i][0]} ${entries[i][1]}`);
    }

    if (outputLines.length > 0) {
        process.stdout.write(outputLines.join('\n') + '\n');
    }
}

main();

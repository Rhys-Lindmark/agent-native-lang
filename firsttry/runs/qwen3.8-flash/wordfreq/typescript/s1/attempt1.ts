// solution.ts
import { readFileSync } from 'fs';

function main(): void {
    try {
        const input = readFileSync(0, 'utf8');
        
        // Find the first newline to split k and text
        const firstNewlineIndex = input.indexOf('\n');
        let kStr: string;
        let text: string;
        
        if (firstNewlineIndex === -1) {
            // No newline found, entire input is k line? Or empty?
            // If input is just "2", then k=2, text=""
            kStr = input.trim();
            text = "";
        } else {
            kStr = input.substring(0, firstNewlineIndex).trim();
            text = input.substring(firstNewlineIndex + 1);
        }
        
        const k = parseInt(kStr, 10);
        if (isNaN(k) || k < 0) {
            // Invalid k, but spec says 0 <= k <= 1000. 
            // If invalid, we might print nothing or ERR. Let's assume valid per spec.
            // But to be safe, if parsing fails, exit gracefully.
            return;
        }
        
        if (k === 0) {
            return;
        }
        
        // Convert ASCII uppercase to lowercase
        let lowerText = '';
        for (let i = 0; i < text.length; i++) {
            const c = text.charCodeAt(i);
            if (c >= 65 && c <= 90) { // A-Z
                lowerText += String.fromCharCode(c + 32);
            } else {
                lowerText += text[i];
            }
        }
        
        // Extract words: maximal runs of [a-z0-9]
        const wordCounts = new Map<string, number>();
        let currentWord = '';
        
        for (let i = 0; i < lowerText.length; i++) {
            const c = lowerText.charCodeAt(i);
            // Check if character is in [a-z0-9]
            // a-z: 97-122, 0-9: 48-57
            if ((c >= 97 && c <= 122) || (c >= 48 && c <= 57)) {
                currentWord += lowerText[i];
            } else {
                if (currentWord.length > 0) {
                    wordCounts.set(currentWord, (wordCounts.get(currentWord) || 0) + 1);
                    currentWord = '';
                }
            }
        }
        // Don't forget the last word if text doesn't end with separator
        if (currentWord.length > 0) {
            wordCounts.set(currentWord, (wordCounts.get(currentWord) || 0) + 1);
        }
        
        // Convert map to array of entries
        const entries: Array<[string, number]> = [];
        for (const [word, count] of wordCounts) {
            entries.push([word, count]);
        }
        
        // Sort by count descending, then by word ascending byte order
        entries.sort((a, b) => {
            if (b[1] !== a[1]) {
                return b[1] - a[1]; // Descending by count
            }
            // Ascending by word using byte order comparison
            // Since our words only contain [a-z0-9], standard lexicographic comparison works
            // as UTF-8/UTF-16 code points align with byte order for these ASCII chars.
            if (a[0] < b[0]) return -1;
            if (a[0] > b[0]) return 1;
            return 0;
        });
        
        // Output top k
        const outputLines: string[] = [];
        for (let i = 0; i < Math.min(k, entries.length); i++) {
            outputLines.push(`${entries[i][0]} ${entries[i][1]}`);
        }
        
        process.stdout.write(outputLines.join('\n') + (outputLines.length > 0 ? '\n' : ''));
        
    } catch (e) {
        // On any error, print ERR and exit with status 0
        process.stdout.write('ERR\n');
    }
}

main();

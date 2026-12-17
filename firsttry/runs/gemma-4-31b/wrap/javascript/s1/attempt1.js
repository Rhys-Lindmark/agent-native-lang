const fs = require('fs');

/**
 * Word-wrap text to a width W.
 * Reads from stdin, writes to stdout.
 * Node 22 CommonJS.
 */

function solve() {
    let input;
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        return;
    }

    if (!input) return;

    const lines = input.split(/\r?\n/);
    const firstLine = lines[0].trim();

    // Validate W: decimal integer 1-200, no sign, no leading zero
    if (!/^[1-9][0-9]{0,2}$/.test(firstLine)) {
        process.stdout.write('ERR\n');
        return;
    }
    const W = parseInt(firstLine, 10);
    if (W < 1 || W > 200) {
        process.stdout.write('ERR\n');
        return;
    }

    // Extract text after the first line
    const textLines = lines.slice(1);
    const paragraphs = [];
    let currentParagraph = [];

    for (let line of textLines) {
        const words = line.trim().split(/\s+/).filter(w => w.length > 0);
        if (words.length > 0) {
            currentParagraph.push(...words);
        } else {
            if (currentParagraph.length > 0) {
                paragraphs.push(currentParagraph);
                currentParagraph = [];
            }
        }
    }
    if (currentParagraph.length > 0) {
        paragraphs.push(currentParagraph);
    }

    let firstParaPrinted = false;

    for (const para of paragraphs) {
        if (!firstParaPrinted) {
            firstParaPrinted = true;
        } else {
            process.stdout.write('\n');
        }

        let currentLine = "";
        
        for (let i = 0; i < para.length; i++) {
            const word = para[i];
            
            // If word is longer than W, it needs special handling
            if (word.length > W) {
                // 1. If current line is not empty, print it and start fresh
                if (currentLine.length > 0) {
                    process.stdout.write(currentLine + '\n');
                    currentLine = "";
                }

                // 2. Split the long word into chunks of exactly W
                let remainingWord = word;
                while (remainingWord.length > W) {
                    process.stdout.write(remainingWord.substring(0, W) + '\n');
                    remainingWord = remainingWord.substring(W);
                }
                // 3. The remainder becomes the start of the current line
                currentLine = remainingWord;
            } else {
                // Word fits within W
                if (currentLine.length === 0) {
                    currentLine = word;
                } else {
                    // Check if it fits with a space
                    if (currentLine.length + 1 + word.length <= W) {
                        currentLine += " " + word;
                    } else {
                        process.stdout.write(currentLine + '\n');
                        currentLine = word;
                    }
                }
            }
        }
        if (currentLine.length > 0) {
            process.stdout.write(currentLine + '\n');
        }
    }
}

solve();

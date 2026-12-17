import * as fs from 'node:fs';

/**
 * The program reads from stdin, parses a width W, and word-wraps text
 * according to specific greedy rules.
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    if (!input) return;

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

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

    // The rest of the input is text.
    const textLines = lines.slice(1);
    const paragraphs: string[][] = [];
    let currentParagraph: string[] = [];

    for (const line of textLines) {
        const words = line.trim().split(/\s+/).filter(w => w.length > 0);
        if (words.length > 0) {
            // The task defines a word as a maximal run of non-space, non-newline.
            // We need to preserve all words in the line.
            // Since we split by whitespace, we get all words.
            // However, a line might have spaces between words.
            // Let's refine: split the line by whitespace to get words.
            const lineWords = line.split(/[ \t]+/).filter(w => w.length > 0);
            currentParagraph.push(...lineWords);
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

    const outputParagraphs: string[] = [];

    for (const paragraph of paragraphs) {
        const wrappedLines: string[] = [];
        let currentLine = "";

        for (const word of paragraph) {
            if (word.length <= W) {
                if (currentLine === "") {
                    currentLine = word;
                } else if (currentLine.length + 1 + word.length <= W) {
                    currentLine += " " + word;
                } else {
                    wrappedLines.push(currentLine);
                    currentLine = word;
                }
            } else {
                // Word longer than W
                if (currentLine !== "") {
                    wrappedLines.push(currentLine);
                    currentLine = "";
                }
                
                let remainingWord = word;
                while (remainingWord.length > W) {
                    wrappedLines.push(remainingWord.substring(0, W));
                    remainingWord = remainingWord.substring(W);
                }
                currentLine = remainingWord;
            }
        }
        if (currentLine !== "") {
            wrappedLines.push(currentLine);
        }
        outputParagraphs.push(wrappedLines.join('\n'));
    }

    process.stdout.write(outputParagraphs.join('\n\n') + (outputParagraphs.length > 0 ? '\n' : ''));
}

solve();

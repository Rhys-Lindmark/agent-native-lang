import * as fs from 'node:fs';

/**
 * Word-wrap text to a specific width W.
 * Constraints: 
 * - Width W: 1 to 200, no sign, no leading zero.
 * - Greedy wrapping.
 * - Words longer than W are split into chunks of W.
 * - Paragraphs separated by one or more blank lines.
 * - Exactly one empty line between output paragraphs.
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    if (!input) return;

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    const firstLine = lines[0].trim();
    
    // Validation for W: 1-200, no sign, no leading zero.
    // Regex check: digits only, no leading zero unless it's just '0' (but range is 1-200).
    if (!/^\d+$/.test(firstLine) || (firstLine.length > 1 && firstLine[0] === '0')) {
        process.stdout.write('ERR\n');
        return;
    }

    const W = parseInt(firstLine, 10);
    if (isNaN(W) || W < 1 || W > 200) {
        process.stdout.write('ERR\n');
        return;
    }

    // The rest of the input is the text
    const textLines = lines.slice(1);
    const paragraphs: string[][] = [];
    let currentParagraph: string[] = [];

    for (const line of textLines) {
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

    const outputParagraphs: string[] = [];

    for (const paragraph of paragraphs) {
        const wrappedLines: string[] = [];
        let currentLine = "";

        for (let word of paragraph) {
            // Handle words longer than W by splitting them
            const parts: string[] = [];
            if (word.length > W) {
                for (let i = 0; i < word.length; i += W) {
                    parts.push(word.substring(i, i + W));
                }
            } else {
                parts.push(word);
            }

            for (let i = 0; i < parts.length; i++) {
                const part = parts[i];
                const isLastPart = i === parts.length - 1;

                if (currentLine === "") {
                    currentLine = part;
                } else {
                    if (currentLine.length + 1 + part.length <= W) {
                        currentLine += " " + part;
                    } else {
                        wrappedLines.push(currentLine);
                        currentLine = part;
                    }
                }

                // If this part exactly filled the width and it's not the last part 
                // of a split word, the next part must start on a new line.
                // However, the greedy logic handles the "too long" part naturally 
                // because if part.length == W, the next part will definitely 
                // exceed W when adding a space.
            }
        }
        if (currentLine) {
            wrappedLines.push(currentLine);
        }
        outputParagraphs.push(wrappedLines.join('\n'));
    }

    process.stdout.write(outputParagraphs.join('\n\n') + (outputParagraphs.length > 0 ? '\n' : ''));
}

solve();

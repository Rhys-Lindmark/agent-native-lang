"use strict";

const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    if (!input) return;

    const lines = input.split(/\r?\n/);
    if (lines.length === 0) return;

    // Validate Width W
    const firstLine = lines[0].trim();
    if (!firstLine || !/^[1-9][0-9]{0,2}$/.test(firstLine)) {
        process.stdout.write("ERR\n");
        return;
    }
    const W = parseInt(firstLine, 10);
    if (W < 1 || W > 200) {
        process.stdout.write("ERR\n");
        return;
    }

    // Extract paragraphs
    // A paragraph is a sequence of lines containing at least one word
    const textLines = lines.slice(1);
    const paragraphs = [];
    let currentParagraph = [];

    for (let i = 0; i < textLines.length; i++) {
        const line = textLines[i];
        const wordsInLine = line.trim().split(/\s+/).filter(w => w.length > 0);
        
        if (wordsInLine.length > 0) {
            currentParagraph.push(wordsInLine);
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

    const resultParagraphs = [];

    for (const p of paragraphs) {
        // Flatten paragraph into a single list of words
        const allWords = [].concat(...p);
        const wrappedLines = [];
        let currentLine = "";

        for (let word of allWords) {
            // Handle words longer than W
            if (word.length > W) {
                // If current line has content, push it first
                if (currentLine.length > 0) {
                    wrappedLines.push(currentLine);
                    currentLine = "";
                }

                // Split long word into pieces of W
                while (word.length > W) {
                    wrappedLines.push(word.substring(0, W));
                    word = word.substring(W);
                }
                // The remainder of the long word starts the next line
                currentLine = word;
            } else {
                // Normal word wrapping
                if (currentLine.length === 0) {
                    currentLine = word;
                } else {
                    if (currentLine.length + 1 + word.length <= W) {
                        currentLine += " " + word;
                    } else {
                        wrappedLines.push(currentLine);
                        currentLine = word;
                    }
                }
            }
        }
        if (currentLine.length > 0) {
            wrappedLines.push(currentLine);
        }
        resultParagraphs.push(wrappedLines.join('\n'));
    }

    if (resultParagraphs.length > 0) {
        process.stdout.write(resultParagraphs.join('\n\n') + '\n');
    }
}

solve();

import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    
    // Split into lines. We need to handle the first line specially for width validation.
    // If there's no newline in input, the whole thing is just one line (the width).
    let lines: string[];
    if (input.length === 0) {
        process.stdout.write('ERR\n');
        return;
    }
    
    // Find the first newline
    const firstNewlineIndex = input.indexOf('\n');
    if (firstNewlineIndex === -1) {
        // Only one line, which should be the width
        const widthStr = input;
        if (!isValidWidth(widthStr)) {
            process.stdout.write('ERR\n');
            return;
        }
        // No text after width, so no paragraphs
        return;
    } else {
        const widthStr = input.substring(0, firstNewlineIndex);
        if (!isValidWidth(widthStr)) {
            process.stdout.write('ERR\n');
            return;
        }
        const W = parseInt(widthStr, 10);
        const restOfInput = input.substring(firstNewlineIndex + 1);
        
        // Process the rest of the input
        const result = wrapText(restOfInput, W);
        process.stdout.write(result);
    }
}

function isValidWidth(s: string): boolean {
    if (s.length === 0) return false;
    // Must be decimal integer from 1 to 200 with no sign and no leading zero
    if (s[0] === '0') return false;
    if (s[0] < '1' || s[0] > '9') return false;
    for (let i = 1; i < s.length; i++) {
        if (s[i] < '0' || s[i] > '9') return false;
    }
    const num = parseInt(s, 10);
    if (num < 1 || num > 200) return false;
    return true;
}

interface Paragraph {
    words: string[];
}

function extractParagraphs(text: string): Paragraph[] {
    const paragraphs: Paragraph[] = [];
    const lines = text.split('\n');
    
    let currentWords: string[] = [];
    
    for (const line of lines) {
        // Extract words from this line: maximal runs of characters other than space and newline
        // Since we split by \n, there are no newlines in `line`. Words are separated by spaces.
        const trimmedLine = line.trim();
        
        if (trimmedLine.length === 0) {
            // Line has no words (empty or only spaces)
            if (currentWords.length > 0) {
                paragraphs.push({ words: currentWords });
                currentWords = [];
            }
        } else {
            // This line contains at least one word
            // Split by spaces to get words
            const words = line.split(' ');
            for (const w of words) {
                if (w.length > 0) {
                    currentWords.push(w);
                }
            }
        }
    }
    
    // Don't forget the last paragraph
    if (currentWords.length > 0) {
        paragraphs.push({ words: currentWords });
    }
    
    return paragraphs;
}

function wrapParagraph(words: string[], W: number): string[] {
    const outputLines: string[] = [];
    let currentLine = '';
    
    for (const word of words) {
        if (word.length > W) {
            // Word longer than W: cut into pieces of exactly W characters
            // First, if current line is not empty, we need to flush it? 
            // "A word longer than W starts a new line (unless the current line is empty)"
            // So if current line has content, start a new line before cutting this word.
            if (currentLine.length > 0) {
                outputLines.push(currentLine);
                currentLine = '';
            }
            
            // Now cut the word into pieces of W characters
            let remaining = word;
            while (remaining.length > W) {
                const piece = remaining.substring(0, W);
                outputLines.push(piece);
                remaining = remaining.substring(W);
            }
            // The remainder (if any, shorter than W) begins the next line
            if (remaining.length > 0) {
                currentLine = remaining;
            }
        } else {
            // Normal word handling
            if (currentLine.length === 0) {
                // Current line is empty, just put the word on it
                currentLine = word;
            } else {
                // Check if adding a space and the word keeps us within W
                const potentialLength = currentLine.length + 1 + word.length;
                if (potentialLength <= W) {
                    currentLine += ' ' + word;
                } else {
                    // Start a new line with this word
                    outputLines.push(currentLine);
                    currentLine = word;
                }
            }
        }
    }
    
    // Flush the last line if non-empty
    if (currentLine.length > 0) {
        outputLines.push(currentLine);
    }
    
    return outputLines;
}

function wrapText(text: string, W: number): string {
    const paragraphs = extractParagraphs(text);
    
    if (paragraphs.length === 0) {
        return '';
    }
    
    const allOutputLines: string[][] = [];
    for (const para of paragraphs) {
        const wrapped = wrapParagraph(para.words, W);
        allOutputLines.push(wrapped);
    }
    
    // Build final output: each paragraph's lines followed by an empty line between consecutive paragraphs
    const resultParts: string[] = [];
    for (let i = 0; i < allOutputLines.length; i++) {
        const lines = allOutputLines[i];
        for (const line of lines) {
            resultParts.push(line + '\n');
        }
        if (i < allOutputLines.length - 1) {
            resultParts.push('\n');
        }
    }
    
    return resultParts.join('');
}

main();

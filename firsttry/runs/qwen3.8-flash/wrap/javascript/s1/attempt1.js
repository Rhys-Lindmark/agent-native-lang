const fs = require('fs');

function main() {
    // Read all input from stdin
    const input = fs.readFileSync(0, 'utf8');
    
    if (input.length === 0) {
        return;
    }
    
    // Split into lines. We need to handle the first line as width, rest as text.
    // Note: The input might have \r\n or \n. Let's normalize by splitting on newlines.
    // But careful: "The rest of the input is text." So we take everything after the first newline.
    
    let nlIndex = input.indexOf('\n');
    let widthStr;
    let textContent;
    
    if (nlIndex === -1) {
        // Only one line, which should be the width. No text content.
        widthStr = input.trim();
        textContent = '';
    } else {
        widthStr = input.substring(0, nlIndex).trim();
        textContent = input.substring(nlIndex + 1);
    }
    
    // Validate width
    // Must be decimal integer from 1 to 200 with no sign and no leading zero
    if (!/^[1-9]\d*$/.test(widthStr)) {
        process.stdout.write('ERR\n');
        return;
    }
    
    const W = parseInt(widthStr, 10);
    if (W < 1 || W > 200) {
        process.stdout.write('ERR\n');
        return;
    }
    
    // Now process textContent
    // A word is a maximal run of characters other than space and newline.
    // A paragraph is a run of lines that contain at least one word; paragraphs are separated by one or more lines with no words.
    
    // Split textContent into lines
    // Handle different line endings: \r\n, \n, \r
    // Normalize line endings to \n for easier processing
    let normalizedText = textContent.replace(/\r\n/g, '\n').replace(/\r/g, '\n');
    
    const lines = normalizedText.split('\n');
    
    // Extract words from each line
    // A word is a maximal run of non-space, non-newline characters. Since we split by newlines already, 
    // within each line, words are separated by spaces.
    // Actually, "space" here likely means ASCII space (0x20). Tabs? The problem says "space and newline". 
    // Let's assume only regular space ' ' separates words, and tabs are part of words unless specified otherwise.
    // Re-reading: "A word is a maximal run of characters other than space and newline."
    // This implies any character that is not ' ' and not '\n'/'\r' is part of a word.
    // So tabs would be part of words. Multiple spaces between words create empty gaps but don't affect word extraction.
    
    // For each line, extract words
    function getWordsFromLine(line) {
        // Words are sequences of chars that are not space (' ')
        // Newlines are already handled by splitting lines.
        const words = [];
        let currentWord = '';
        for (let i = 0; i < line.length; i++) {
            const ch = line[i];
            if (ch === ' ') {
                if (currentWord.length > 0) {
                    words.push(currentWord);
                    currentWord = '';
                }
            } else {
                currentWord += ch;
            }
        }
        if (currentWord.length > 0) {
            words.push(currentWord);
        }
        return words;
    }
    
    // Group lines into paragraphs
    // Paragraphs are runs of lines that contain at least one word.
    // Separated by one or more lines with no words.
    
    const paragraphs = []; // Each paragraph is an array of words
    
    let currentParagraphWords = [];
    
    for (const line of lines) {
        const wordsInLine = getWordsFromLine(line);
        
        if (wordsInLine.length > 0) {
            // This line has words, so it belongs to a paragraph
            currentParagraphWords.push(...wordsInLine);
        } else {
            // This line has no words (empty or only spaces)
            // If we were accumulating a paragraph, finish it
            if (currentParagraphWords.length > 0) {
                paragraphs.push(currentParagraphWords);
                currentParagraphWords = [];
            }
            // Otherwise, just skip this separator line
        }
    }
    
    // Don't forget the last paragraph if there was one
    if (currentParagraphWords.length > 0) {
        paragraphs.push(currentParagraphWords);
    }
    
    // If there are no words in any paragraph, print nothing
    if (paragraphs.length === 0) {
        return;
    }
    
    // Wrap each paragraph greedily
    function wrapParagraph(words, maxWidth) {
        const outputLines = [];
        let currentLine = '';
        
        for (const word of words) {
            if (word.length > maxWidth) {
                // Word longer than maxWidth
                
                // If current line is not empty, flush it first
                if (currentLine.length > 0) {
                    outputLines.push(currentLine);
                    currentLine = '';
                }
                
                // Cut the long word into pieces of exactly maxWidth
                let remaining = word;
                while (remaining.length > maxWidth) {
                    const piece = remaining.substring(0, maxWidth);
                    outputLines.push(piece);
                    remaining = remaining.substring(maxWidth);
                }
                
                // The remainder (if any, shorter than maxWidth) begins the next line
                if (remaining.length > 0) {
                    currentLine = remaining;
                }
            } else {
                // Normal word
                if (currentLine.length === 0) {
                    // Current line is empty, just add the word
                    currentLine = word;
                } else {
                    // Check if adding this word (with a preceding space) fits
                    if (currentLine.length + 1 + word.length <= maxWidth) {
                        currentLine += ' ' + word;
                    } else {
                        // Doesn't fit, start a new line
                        outputLines.push(currentLine);
                        currentLine = word;
                    }
                }
            }
        }
        
        // Flush the last line if not empty
        if (currentLine.length > 0) {
            outputLines.push(currentLine);
        }
        
        return outputLines;
    }
    
    // Process all paragraphs and build output
    const allOutputLines = [];
    
    for (let i = 0; i < paragraphs.length; i++) {
        const wrappedLines = wrapParagraph(paragraphs[i], W);
        allOutputLines.push(...wrappedLines);
        
        // Add empty line between consecutive paragraphs
        if (i < paragraphs.length - 1) {
            allOutputLines.push('');
        }
    }
    
    // Print output
    // Every printed line ends with a newline.
    const output = allOutputLines.map(line => line + '\n').join('');
    process.stdout.write(output);
}

main();
process.exit(0);

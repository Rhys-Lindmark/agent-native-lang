#!/usr/bin/env node

import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf8');
    
    // Split into lines. Note: if input ends with newline, split may produce an empty last element.
    // We need to handle the first line specially.
    const lines = input.split(/\r?\n/);
    
    if (lines.length === 0) {
        console.log('ERR');
        process.exit(0);
    }
    
    const firstLine = lines[0];
    
    // Validate width W: decimal integer from 1 to 200, no sign, no leading zero.
    // Regex for positive integer without leading zeros: ^[1-9][0-9]*$
    // But we also need to ensure it's not just "0" or negative etc. The regex above handles that.
    // Also check range 1-200.
    if (!/^[1-9][0-9]*$/.test(firstLine)) {
        console.log('ERR');
        process.exit(0);
    }
    
    const W = parseInt(firstLine, 10);
    if (W < 1 || W > 200) {
        console.log('ERR');
        process.exit(0);
    }
    
    // The rest of the input is text. It could be empty if there are no more lines.
    // If input was just "10\n", then lines = ["10", ""], so remainingLines = [""].
    // If input was just "10", then lines = ["10"], remainingLines = [].
    
    let remainingLines: string[];
    if (lines.length <= 1) {
        remainingLines = [];
    } else {
        remainingLines = lines.slice(1);
    }
    
    // Identify paragraphs.
    // A paragraph is a run of lines that contain at least one word.
    // Paragraphs are separated by one or more lines with no words (empty or only spaces).
    // A word is a maximal run of characters other than space and newline.
    // Since we already split by newlines, each line is a string.
    // A line has at least one word if it contains at least one non-space character.
    
    const paragraphs: string[][] = [];
    let currentParagraph: string[] = [];
    
    for (const line of remainingLines) {
        // Check if line has any word: does it contain any non-whitespace character?
        // According to definition: "A word is a maximal run of characters other than space and newline."
        // So spaces and newlines are separators. Other whitespace like tabs? 
        // The problem says "space and newline". Let's assume literal space ' ' and newline '\n'.
        // However, typically in such problems, "space" might mean any whitespace. 
        // But the definition explicitly says "other than space and newline". 
        // Let's stick to the literal interpretation: only ' ' and '\n' separate words.
        // Wait, the input is read as text. Newlines were used to split lines.
        // Within a line, only ' ' separates words according to strict reading?
        // "A word is a maximal run of characters other than space and newline."
        // This implies tabs, etc., are part of words.
        // And "paragraphs are separated by one or more lines with no words (empty or only spaces)."
        // This confirms that only spaces and newlines matter for structure.
        
        // Does this line have at least one word?
        // A word exists if there is at least one character that is not ' '.
        // Because newlines are already handled by splitting.
        if (line.length === 0) {
            // Empty line -> separator
            if (currentParagraph.length > 0) {
                paragraphs.push(currentParagraph);
                currentParagraph = [];
            }
        } else if (/^ +$/.test(line)) {
            // Line with only spaces -> separator
            if (currentParagraph.length > 0) {
                paragraphs.push(currentParagraph);
                currentParagraph = [];
            }
        } else {
            // Has at least one non-space character -> part of paragraph
            currentParagraph.push(line);
        }
    }
    
    // Push last paragraph if any
    if (currentParagraph.length > 0) {
        paragraphs.push(currentParagraph);
    }
    
    // Now wrap each paragraph greedily.
    const outputParagraphs: string[] = [];
    
    for (const paraLines of paragraphs) {
        // Extract all words from the paragraph.
        // Words are maximal runs of characters other than ' ' and '\n'.
        // Since we are processing line by line within a paragraph, we can join them with spaces?
        // No, because newlines within a paragraph don't necessarily separate words in the wrapping sense?
        // Actually, the wrapping happens on the sequence of words.
        // The original line breaks within a paragraph are ignored for wrapping purposes?
        // "Wrap each paragraph greedily... put each word on the current output line..."
        // Yes, we extract all words from all lines in the paragraph, preserving order.
        
        const words: string[] = [];
        for (const line of paraLines) {
            // Split by space. But careful: multiple spaces create empty strings.
            // We want maximal runs of non-space characters.
            // So filter out empty strings resulting from split.
            const parts = line.split(' ');
            for (const part of parts) {
                if (part.length > 0) {
                    words.push(part);
                }
            }
        }
        
        if (words.length === 0) {
            continue; // Should not happen given how paragraphs are defined, but safe.
        }
        
        const wrappedLines: string[] = [];
        let currentLineWords: string[] = [];
        let currentLineLength = 0;
        
        for (let i = 0; i < words.length; i++) {
            const word = words[i];
            
            // Case 1: Word length > W
            if (word.length > W) {
                // Start a new line if current line is not empty
                if (currentLineWords.length > 0) {
                    wrappedLines.push(currentLineWords.join(' '));
                    currentLineWords = [];
                    currentLineLength = 0;
                }
                
                // Cut the long word into pieces of exactly W characters
                let remaining = word;
                while (remaining.length > W) {
                    wrappedLines.push(remaining.substring(0, W));
                    remaining = remaining.substring(W);
                }
                
                // The remainder (if any, shorter than W) begins the next line
                if (remaining.length > 0) {
                    currentLineWords.push(remaining);
                    currentLineLength = remaining.length;
                }
                // Note: Later words may follow it on that line as usual.
                // So we continue to next iteration, and the next word will be added to this line if fits.
            } else {
                // Case 2: Word length <= W
                
                // Try to add to current line
                // If current line is empty, adding word makes length = word.length
                // If current line is not empty, adding word makes length = currentLineLength + 1 (space) + word.length
                
                let newLength: number;
                if (currentLineWords.length === 0) {
                    newLength = word.length;
                } else {
                    newLength = currentLineLength + 1 + word.length;
                }
                
                if (newLength <= W) {
                    currentLineWords.push(word);
                    currentLineLength = newLength;
                } else {
                    // Start a new line with this word
                    wrappedLines.push(currentLineWords.join(' '));
                    currentLineWords = [word];
                    currentLineLength = word.length;
                }
            }
        }
        
        // Add the last line if any
        if (currentLineWords.length > 0) {
            wrappedLines.push(currentLineWords.join(' '));
        }
        
        outputParagraphs.push(wrappedLines.join('\n'));
    }
    
    // Print the wrapped paragraphs with exactly one empty line between consecutive paragraphs.
    // Every printed line ends with a newline.
    // If there are no words, print nothing.
    
    if (outputParagraphs.length === 0) {
        // Do nothing
    } else {
        const finalOutput = outputParagraphs.join('\n\n') + '\n';
        process.stdout.write(finalOutput);
    }
}

main();
process.exit(0);

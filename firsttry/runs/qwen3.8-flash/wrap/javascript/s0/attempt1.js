const fs = require('fs');

function main() {
  const input = fs.readFileSync(0, 'utf8');
  
  // Find the first line (width)
  let newlineIdx = input.indexOf('\n');
  if (newlineIdx === -1) {
    // No newline at all, entire input is just the width line or empty
    process.stdout.write('ERR\n');
    return;
  }
  
  const widthStr = input.substring(0, newlineIdx);
  const rest = input.substring(newlineIdx + 1);
  
  // Validate width: decimal integer from 1 to 200, no sign, no leading zero
  if (!/^[1-9][0-9]*$/.test(widthStr)) {
    process.stdout.write('ERR\n');
    return;
  }
  
  const W = parseInt(widthStr, 10);
  if (W < 1 || W > 200) {
    process.stdout.write('ERR\n');
    return;
  }
  
  // Split rest into lines
  const lines = rest.split(/\r?\n/);
  
  // Group lines into paragraphs
  // A paragraph is a run of lines that contain at least one word.
  // Paragraphs are separated by one or more lines with no words (empty or only spaces).
  // A word is a maximal run of characters other than space and newline.
  
  const paragraphs = [];
  let currentParagraphLines = [];
  
  for (const line of lines) {
    // Check if this line contains at least one word
    // A word is a maximal run of chars other than space and newline.
    // Since we already split by newlines, we just need to check for non-space characters.
    // Actually, "word" means any sequence of non-whitespace (space and newline) characters.
    // Within a single line (no newlines), a word exists if there's at least one non-space char.
    const hasWord = /\S/.test(line);
    
    if (hasWord) {
      currentParagraphLines.push(line);
    } else {
      if (currentParagraphLines.length > 0) {
        paragraphs.push(currentParagraphLines);
        currentParagraphLines = [];
      }
      // Empty/space-only lines between paragraphs are separators, not part of any paragraph
    }
  }
  
  // Don't forget the last paragraph if it exists
  if (currentParagraphLines.length > 0) {
    paragraphs.push(currentParagraphLines);
  }
  
  // Now wrap each paragraph greedily
  const wrappedParagraphs = [];
  
  for (const paraLines of paragraphs) {
    // Extract all words from the paragraph lines in order
    const words = [];
    for (const line of paraLines) {
      // Split by whitespace to get words
      const parts = line.trim().split(/\s+/);
      for (const p of parts) {
        if (p.length > 0) {
          words.push(p);
        }
      }
    }
    
    // Greedy wrapping
    const outputLines = [];
    let currentLine = '';
    
    for (let i = 0; i < words.length; i++) {
      const word = words[i];
      
      // Check if word is longer than W
      if (word.length > W) {
        // If current line is not empty, start a new line first
        if (currentLine.length > 0) {
          outputLines.push(currentLine);
          currentLine = '';
        }
        
        // Cut the long word into pieces of exactly W characters
        let remaining = word;
        while (remaining.length >= W) {
          outputLines.push(remaining.substring(0, W));
          remaining = remaining.substring(W);
        }
        
        // The remainder (if any, shorter than W) begins the next line
        if (remaining.length > 0) {
          currentLine = remaining;
        }
        // Note: after placing the remainder, later words may follow on that line as usual.
        // We continue to the next word which will try to fit on currentLine.
      } else {
        // Word fits within W
        if (currentLine.length === 0) {
          // Current line is empty, just put the word
          currentLine = word;
        } else {
          // Try to add word with a single space
          const candidate = currentLine + ' ' + word;
          if (candidate.length <= W) {
            currentLine = candidate;
          } else {
            // Start a new line with the word
            outputLines.push(currentLine);
            currentLine = word;
          }
        }
      }
    }
    
    // Push the last line if not empty
    if (currentLine.length > 0) {
      outputLines.push(currentLine);
    }
    
    wrappedParagraphs.push(outputLines);
  }
  
  // Print wrapped paragraphs with exactly one empty line between consecutive paragraphs
  const resultParts = [];
  for (let i = 0; i < wrappedParagraphs.length; i++) {
    if (i > 0) {
      resultParts.push(''); // empty line separator
    }
    for (const line of wrappedParagraphs[i]) {
      resultParts.push(line);
    }
  }
  
  if (resultParts.length === 0) {
    // No words at all, print nothing
    return;
  }
  
  // Every printed line ends with a newline
  const output = resultParts.map(l => l + '\n').join('');
  process.stdout.write(output);
}

main();
process.exit(0);

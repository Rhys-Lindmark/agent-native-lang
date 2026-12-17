const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

let width = null;
let currentParagraph = [];
let paragraphs = [];
let inParagraph = false;

rl.on('line', (line) => {
  const trimmedLine = line.trim();

  if (width === null) {
    // First line is the width
    if (/^[1-9]\d{0,2}$/.test(trimmedLine) && parseInt(trimmedLine) <= 200) {
      width = parseInt(trimmedLine);
    } else {
      console.log('ERR');
      process.exit(0);
    }
  } else {
    if (trimmedLine === '') {
      // Empty line - end of paragraph if we were in one
      if (inParagraph) {
        paragraphs.push(currentParagraph);
        currentParagraph = [];
        inParagraph = false;
      }
    } else {
      // Non-empty line - split into words
      const words = trimmedLine.split(/\s+/);
      if (inParagraph) {
        currentParagraph.push(...words);
      } else {
        currentParagraph = words;
        inParagraph = true;
      }
    }
  }
});

rl.on('close', () => {
  // Handle last paragraph if file doesn't end with empty line
  if (inParagraph) {
    paragraphs.push(currentParagraph);
  }

  // Process each paragraph
  const outputLines = [];
  for (let i = 0; i < paragraphs.length; i++) {
    const paragraph = paragraphs[i];
    if (paragraph.length === 0) continue;

    let currentLine = '';
    for (const word of paragraph) {
      // Handle word longer than width
      if (word.length > width) {
        if (currentLine !== '') {
          outputLines.push(currentLine);
          currentLine = '';
        }

        // Split into chunks of exactly width
        let remaining = word;
        while (remaining.length > width) {
          outputLines.push(remaining.substring(0, width));
          remaining = remaining.substring(width);
        }
        currentLine = remaining;
        continue;
      }

      // Normal case
      if (currentLine === '') {
        currentLine = word;
      } else if (currentLine.length + 1 + word.length <= width) {
        currentLine += ' ' + word;
      } else {
        outputLines.push(currentLine);
        currentLine = word;
      }
    }

    if (currentLine !== '') {
      outputLines.push(currentLine);
    }

    if (i < paragraphs.length - 1) {
      outputLines.push('');
    }
  }

  // Print the result
  console.log(outputLines.join('\n'));
  process.exit(0);
});

// Handle any errors by printing ERR and exiting
rl.on('error', () => {
  console.log('ERR');
  process.exit(0);
});

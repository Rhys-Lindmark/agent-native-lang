'use strict';

process.stdin.setEncoding('utf8');
let data = '';
process.stdin.on('data', chunk => data += chunk);
process.stdin.on('end', () => {
    const lines = data.split(/\r?\n/);

    // Read width W from first line
    if (lines.length === 0) {
        console.log('ERR');
        process.exit(0);
    }

    const widthStr = lines[0].trim();
    let W;
    if (!/^[1-9]\d?$/.test(widthStr)) {
        console.log('ERR');
        process.exit(0);
    }
    W = parseInt(widthStr, 10);

    // Collect paragraph text (skip first line which is width)
    const paragraphs = [];
    let currentPara = [];

    for (let i = 1; i < lines.length; i++) {
        const line = lines[i];
        // Check if line has any word (non-space characters)
        if (/[^\s]/.test(line)) {
            currentPara.push(line);
        } else {
            if (currentPara.length > 0) {
                paragraphs.push(currentPara.join('\n'));
                currentPara = [];
            }
        }
    }
    // Add last paragraph if exists
    if (currentPara.length > 0) {
        paragraphs.push(currentPara.join('\n'));
    }

    // Process each paragraph
    const outputs = [];
    for (const para of paragraphs) {
        const words = para.split(/\s+/).filter(w => w.length > 0);
        if (words.length === 0) continue;

        let outputLines = [];
        let currentLine = '';

        for (const word of words) {
            if (word.length > W) {
                // Handle long word
                if (currentLine.length > 0) {
                    outputLines.push(currentLine);
                    currentLine = '';
                }

                // Split long word into chunks of W
                let remaining = word;
                while (remaining.length > W) {
                    outputLines.push(remaining.substring(0, W));
                    remaining = remaining.substring(W);
                }

                // Start new line with remaining part
                currentLine = remaining;
            } else {
                // Normal word handling
                if (currentLine === '') {
                    currentLine = word;
                } else {
                    if (currentLine.length + 1 + word.length <= W) {
                        currentLine += ' ' + word;
                    } else {
                        outputLines.push(currentLine);
                        currentLine = word;
                    }
                }
            }
        }

        // Add last line
        if (currentLine !== '') {
            outputLines.push(currentLine);
        }

        outputs.push(outputLines.join('\n'));
    }

    // Print outputs with one empty line between paragraphs
    console.log(outputs.join('\n\n'));
    process.exit(0);
});

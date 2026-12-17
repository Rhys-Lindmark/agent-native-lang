"use strict";

const fs = require('fs');

/**
 * Run-Length Encoding
 * Takes a string of letters and returns <count><char> sequence.
 */
function encode(s) {
    if (s.length === 0) return "";
    let result = "";
    let count = 1;
    for (let i = 1; i <= s.length; i++) {
        if (i < s.length && s[i] === s[i - 1]) {
            count++;
        } else {
            result += count + s[i - 1];
            count = 1;
        }
    }
    return result;
}

/**
 * Run-Length Decoding
 * Validates the encoding format and expands it.
 * Valid: sequence of <count><letter> where count >= 1 and no leading zeros.
 */
function decode(s) {
    if (s.length === 0) return "";
    
    // Regular expression to match one <count><letter> pair
    // ^[1-9][0-9]*[a-zA-Z]$
    // We use a global match to iterate through the string
    const regex = /([1-9][0-9]*)([a-zA-Z])/g;
    let result = "";
    let lastIndex = 0;
    let match;

    while ((match = regex.exec(s)) !== null) {
        // Check if there was any gap between matches (invalid characters)
        if (match.index !== lastIndex) {
            return "ERR";
        }
        
        const count = parseInt(match[1], 10);
        const char = match[2];
        result += char.repeat(count);
        lastIndex = regex.lastIndex;
    }

    // If the entire string wasn't consumed by the regex, it's invalid
    if (lastIndex !== s.length) {
        return "ERR";
    }

    return result;
}

function main() {
    // Read from stdin synchronously
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        line = line.trimEnd();
        if (line === "") continue;

        // Split into command and content
        // The first character is the command, the rest (after index 1) is the string
        const cmd = line[0];
        const content = line.slice(2);

        if (cmd === 'E') {
            process.stdout.write(encode(content) + "\n");
        } else if (cmd === 'D') {
            process.stdout.write(decode(content) + "\n");
        }
    }
}

main();

const fs = require('fs');

/**
 * Run-length encoding: 
 * Iterates through the string and counts consecutive identical characters.
 * Example: "aaab" -> "3a1b"
 */
function encode(s) {
    if (s === "") return "";
    let result = "";
    let count = 1;
    for (let i = 0; i < s.length; i++) {
        if (i + 1 < s.length && s[i] === s[i + 1]) {
            count++;
        } else {
            result += count + s[i];
            count = 1;
        }
    }
    return result;
}

/**
 * Run-length decoding:
 * Uses a regular expression to validate and extract <count><char> pairs.
 * Validates that the entire string matches the pattern and counts have no leading zeros.
 */
function decode(s) {
    if (s === "") return "";
    
    // Regex explanation:
    // ^ : start of string
    // ( [1-9][0-9]* [a-zA-Z] ) : Group 1: 1 or more digits (no leading zero) followed by 1 letter
    // * : zero or more repetitions of the group
    // $ : end of string
    const pattern = /^([1-9][0-9]*[a-zA-Z])*$/;
    
    if (!pattern.test(s)) {
        return "ERR";
    }

    let result = "";
    const pairRegex = /([1-9][0-9]*)([a-zA-Z])/g;
    let match;
    
    while ((match = pairRegex.exec(s)) !== null) {
        const count = parseInt(match[1], 10);
        const char = match[2];
        result += char.repeat(count);
    }
    
    return result;
}

function main() {
    // Read from stdin using a buffer to handle potentially large inputs
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        // Skip completely empty lines
        if (line.trim() === "" && line.length === 0) continue;
        // Handle lines that might be just whitespace but not strictly empty
        if (line.length === 0) continue;

        // Command is the first character, content is everything after the first space
        const command = line[0];
        const content = line.substring(2);

        if (command === 'E') {
            process.stdout.write(encode(content) + '\n');
        } else if (command === 'D') {
            process.stdout.write(decode(content) + '\n');
        }
        // Other characters are ignored per task specification
    }
}

main();

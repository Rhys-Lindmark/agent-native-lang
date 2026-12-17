const fs = require('fs');

function main() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n');
    const outputLines = [];

    for (const line of lines) {
        // Skip completely empty lines
        if (line === '') {
            continue;
        }

        // Each line is "E <s>" or "D <s>"
        // The command letter is the first character, then a space, then the rest
        if (line.length < 2 || line[1] !== ' ') {
            // Malformed line? The problem says each input line is E <s> or D <s>.
            // We assume valid format. If not, we might need to handle it, but let's stick to spec.
            // Actually, if the line doesn't match the pattern, what do we do?
            // The problem states: "Each input line is `E <s>` or `D <s>`". So we can assume this format.
            // But just in case, if it doesn't start with E or D followed by space, we might skip or error.
            // Let's check if it starts with 'E ' or 'D '.
            if (!line.startsWith('E ') && !line.startsWith('D ')) {
                // Not a valid command line according to spec. Should we print ERR? 
                // The spec doesn't say. It says "Each input line is...". So we assume they are.
                // However, to be safe, if it's not E or D, maybe skip? Or treat as invalid?
                // Let's look at the examples. They only show valid commands.
                // I'll assume all non-empty lines are well-formed commands.
                // If somehow a line doesn't fit, we could ignore it or print ERR.
                // Given the strictness, let's just process if it starts with E or D.
                // Otherwise, skip? No, better to handle gracefully.
                // Since the problem guarantees the format, we proceed.
                continue;
            }
        }

        const cmd = line[0];
        const s = line.substring(2); // Everything after "X "

        if (cmd === 'E') {
            outputLines.push(encode(s));
        } else if (cmd === 'D') {
            outputLines.push(decode(s));
        }
    }

    console.log(outputLines.join('\n'));
}

function encode(s) {
    if (s === '') {
        return '';
    }

    let result = '';
    let i = 0;
    while (i < s.length) {
        const char = s[i];
        let count = 1;
        let j = i + 1;
        while (j < s.length && s[j] === char) {
            count++;
            j++;
        }
        result += count.toString() + char;
        i = j;
    }
    return result;
}

function decode(s) {
    if (s === '') {
        return '';
    }

    let result = '';
    let i = 0;
    const n = s.length;

    while (i < n) {
        // Parse count: one or more digits
        if (!isDigit(s[i])) {
            return 'ERR';
        }

        // Check for leading zeros: if the first digit is '0', it's invalid unless the number is exactly "0" which is also invalid because count >= 1.
        // Spec: "count is a decimal integer >= 1 with no leading zeros"
        if (s[i] === '0') {
            return 'ERR';
        }

        let countStr = '';
        while (i < n && isDigit(s[i])) {
            countStr += s[i];
            i++;
        }

        const count = parseInt(countStr, 10);
        
        // After digits, must have a letter
        if (i >= n) {
            return 'ERR';
        }

        const char = s[i];
        if (!isLetter(char)) {
            return 'ERR';
        }
        i++;

        result += char.repeat(count);
    }

    return result;
}

function isDigit(c) {
    return c >= '0' && c <= '9';
}

function isLetter(c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

main();

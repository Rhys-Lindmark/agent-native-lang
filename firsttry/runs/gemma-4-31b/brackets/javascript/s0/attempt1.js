const fs = require('fs');

/**
 * The program reads from stdin line by line and checks for bracket balance.
 * Bracket pairs are (), [], {}, <>.
 */
function solve() {
    // Read the entire input from stdin
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    const pairs = {
        ')': '(',
        ']': '[',
        '}': '{',
        '>': '<'
    };
    const openers = new Set(['(', '[', '{', '<']);

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        
        // Skip completely empty lines
        if (line === '' && i === lines.length - 1 && input.endsWith('\n')) {
            // Handle trailing newline split resulting in an extra empty string
            continue;
        }
        if (line === '') continue;

        const stack = [];
        let maxDepth = 0;
        let errorCol = -1;

        for (let col = 0; col < line.length; col++) {
            const char = line[col];
            const columnNum = col + 1;

            if (openers.has(char)) {
                stack.push({ char, col: columnNum });
                maxDepth = Math.max(maxDepth, stack.length);
            } else if (pairs[char]) {
                if (stack.length === 0 || stack[stack.length - 1].char !== pairs[char]) {
                    errorCol = columnNum;
                    break;
                }
                stack.pop();
            }
        }

        if (errorCol !== -1) {
            process.stdout.write(`ERR ${errorCol}\n`);
        } else if (stack.length > 0) {
            // If scan ends with unclosed openers, the error is at the most recent one
            process.stdout.write(`ERR ${stack[stack.length - 1].col}\n`);
        } else {
            process.stdout.write(`OK ${maxDepth}\n`);
        }
    }
}

// Handle the case where the input might be empty or just newlines
try {
    solve();
} catch (e) {
    // Ensure we exit with 0 as per requirements
    process.exit(0);
}

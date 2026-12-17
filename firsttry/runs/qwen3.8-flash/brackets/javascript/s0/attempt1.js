const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split('\n');
    const outputLines = [];

    // Bracket pairs mapping: closing -> opening
    const matchMap = {
        ')': '(',
        ']': '[',
        '}': '{',
        '>': '<'
    };

    const openers = new Set(['(', '[', '{', '<']);
    const closers = new Set([')', ']', '}', '>']);

    for (const line of lines) {
        if (line.length === 0) continue;

        let stack = []; // Each element: { char, col }
        let maxDepth = 0;
        let errorCol = -1;

        for (let i = 0; i < line.length; i++) {
            const ch = line[i];
            const col = i + 1; // 1-based column

            if (openers.has(ch)) {
                stack.push({ char: ch, col: col });
                if (stack.length > maxDepth) {
                    maxDepth = stack.length;
                }
            } else if (closers.has(ch)) {
                if (stack.length === 0) {
                    errorCol = col;
                    break;
                }
                const top = stack[stack.length - 1];
                if (matchMap[ch] !== top.char) {
                    errorCol = col;
                    break;
                }
                stack.pop();
            }
        }

        if (errorCol !== -1) {
            outputLines.push(`ERR ${errorCol}`);
        } else if (stack.length > 0) {
            // The most recently opened one that is still unclosed is at the top of the stack
            const lastUnclosed = stack[stack.length - 1];
            outputLines.push(`ERR ${lastUnclosed.col}`);
        } else {
            outputLines.push(`OK ${maxDepth}`);
        }
    }

    process.stdout.write(outputLines.join('\n') + (outputLines.length > 0 ? '\n' : ''));
}

solve();
process.exit(0);

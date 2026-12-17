const fs = require('fs');

function solve() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n');
    const output = [];

    for (const line of lines) {
        // Skip completely empty lines
        if (line === '') {
            continue;
        }

        const stack = []; // Each element: { char, col }
        let maxDepth = 0;
        let errorCol = null;

        const openers = new Set(['(', '[', '{', '<']);
        const closers = new Map([
            [')', '('],
            [']', '['],
            ['}', '{'],
            ['>', '<']
        ]);

        for (let i = 0; i < line.length; i++) {
            const ch = line[i];
            const col = i + 1; // 1-based column

            if (openers.has(ch)) {
                stack.push({ char: ch, col: col });
                if (stack.length > maxDepth) {
                    maxDepth = stack.length;
                }
            } else if (closers.has(ch)) {
                const expectedOpener = closers.get(ch);
                if (stack.length === 0 || stack[stack.length - 1].char !== expectedOpener) {
                    // Mismatch or no opener available
                    errorCol = col;
                    break;
                } else {
                    stack.pop();
                }
            }
            // Other characters are ignored
        }

        if (errorCol !== null) {
            output.push(`ERR ${errorCol}`);
        } else if (stack.length > 0) {
            // Unclosed brackets remain; report the most recently opened one that is still unclosed
            // The top of the stack is the most recent unclosed opener
            const lastUnclosed = stack[stack.length - 1];
            output.push(`ERR ${lastUnclosed.col}`);
        } else {
            output.push(`OK ${maxDepth}`);
        }
    }

    process.stdout.write(output.join('\n'));
}

solve();
process.exit(0);

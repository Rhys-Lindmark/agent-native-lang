const readline = require('readline');

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

const pairs = {
    ')': '(',
    ']': '[',
    '}': '{',
    '>': '<'
};

const openers = new Set(['(', '[', '{', '<']);

rl.on('line', (line) => {
    if (line.length === 0) return;

    const stack = [];
    let maxDepth = 0;
    let errorCol = -1;

    for (let i = 0; i < line.length; i++) {
        const char = line[i];
        const col = i + 1;

        if (openers.has(char)) {
            stack.push({ char, col });
            if (stack.length > maxDepth) {
                maxDepth = stack.length;
            }
        } else if (pairs[char]) {
            const expected = pairs[char];
            if (stack.length === 0 || stack[stack.length - 1].char !== expected) {
                errorCol = col;
                break;
            }
            stack.pop();
        }
    }

    if (errorCol !== -1) {
        process.stdout.write(`ERR ${errorCol}\n`);
    } else if (stack.length > 0) {
        // If scan ends with unclosed openers, the last one opened is the error
        process.stdout.write(`ERR ${stack[stack.length - 1].col}\n`);
    } else {
        process.stdout.write(`OK ${maxDepth}\n`);
    }
});

rl.on('close', () => {
    process.exit(0);
});

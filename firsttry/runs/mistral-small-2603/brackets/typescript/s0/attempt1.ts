// @ts-check
/// <reference types="node" />

function checkBrackets(line: string): string {
    const stack: Array<{char: string, pos: number}> = [];
    const pairs: Record<string, string> = {'(': ')', '[': ']', '{': '}', '<': '>'};
    let maxDepth = 0;

    for (let i = 0; i < line.length; i++) {
        const char = line[i];
        if (char in pairs) {
            stack.push({char, pos: i});
            maxDepth = Math.max(maxDepth, stack.length);
        } else if (Object.values(pairs).includes(char)) {
            if (stack.length === 0) {
                return `ERR ${i + 1}`;
            }
            const last = stack.pop()!;
            if (pairs[last.char] !== char) {
                return `ERR ${i + 1}`;
            }
        }
    }

    if (stack.length > 0) {
        return `ERR ${stack[stack.length - 1].pos + 1}`;
    }

    return `OK ${maxDepth}`;
}

function main() {
    const readline = require('readline');
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    rl.on('line', (line: string) => {
        if (line.length === 0) return;
        console.log(checkBrackets(line));
    });

    rl.on('close', () => {
        process.exit(0);
    });
}

main();

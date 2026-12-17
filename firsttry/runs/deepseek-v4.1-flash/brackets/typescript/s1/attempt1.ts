import * as readline from "node:readline";

const pairs: { [key: string]: string } = {
    ")": "(",
    "]": "[",
    "}": "{",
    ">": "<",
};
const openers = new Set(["(", "[", "{", "<"]);

function processLine(line: string): string {
    const stack: { ch: string; col: number }[] = [];
    let maxDepth = 0;
    for (let i = 0; i < line.length; i++) {
        const ch = line[i];
        if (openers.has(ch)) {
            stack.push({ ch, col: i + 1 });
            if (stack.length > maxDepth) maxDepth = stack.length;
        } else if (ch in pairs) {
            const expected = pairs[ch];
            if (stack.length === 0 || stack[stack.length - 1].ch !== expected) {
                return `ERR ${i + 1}`;
            }
            stack.pop();
        }
    }
    if (stack.length > 0) {
        return `ERR ${stack[stack.length - 1].col}`;
    }
    return `OK ${maxDepth}`;
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });

rl.on("line", (line: string) => {
    if (line.length === 0) return;
    process.stdout.write(processLine(line) + "\n");
});

rl.on("close", () => {
    process.exit(0);
});

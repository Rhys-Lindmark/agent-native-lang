/// <reference types="node" />

import { stdin, stdout } from 'node:process';

function checkBrackets(line: string): string {
    const stack: Array<{ char: string; col: number }> = [];
    let maxDepth = 0;
    let errCol = -1;

    for (let i = 0; i < line.length; i++) {
        const char = line[i];
        if (char === ' ' || char === '\t') continue;

        if (char === '(' || char === '[' || char === '{' || char === '<') {
            stack.push({ char, col: i + 1 });
            if (stack.length > maxDepth) maxDepth = stack.length;
        } else if (char === ')' || char === ']' || char === '}' || char === '>') {
            const expected = char === ')' ? '(' :
                            char === ']' ? '[' :
                            char === '}' ? '{' : '<';
            if (stack.length === 0 || stack[stack.length - 1].char !== expected) {
                errCol = i + 1;
                break;
            }
            stack.pop();
        }
    }

    if (errCol === -1 && stack.length > 0) {
        errCol = stack[stack.length - 1].col;
    }

    if (errCol === -1) {
        return `OK ${maxDepth}`;
    } else {
        return `ERR ${errCol}`;
    }
}

stdin.setEncoding('utf8');
let buffer = '';

stdin.on('data', (chunk) => {
    buffer += chunk;
});

stdin.on('end', () => {
    const lines = buffer.split('\n');
    for (const line of lines) {
        if (line.trim() === '') continue;
        stdout.write(checkBrackets(line) + '\n');
    }
    stdout.end();
});

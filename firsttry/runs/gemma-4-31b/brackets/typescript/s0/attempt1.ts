import * as readline from 'node:readline';

/**
 * Bracket Balance Checker
 * 
 * Rules:
 * 1. Pairs: (), [], {}, <>
 * 2. OK <depth>: All matched, max depth d.
 * 3. ERR <col>: 
 *    - First mismatching closer's column.
 *    - Or, if scan ends with open brackets, the column of the last opened one.
 */

interface Bracket {
    char: string;
    col: number;
}

const PAIRS: Record<string, string> = {
    ')': '(',
    ']': '[',
    '}': '{',
    '>': '<',
};

const OPENERS = new Set(['(', '[', '{', '<']);

function solve() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false,
    });

    rl.on('line', (line: string) => {
        // Skip completely empty lines
        if (line.length === 0) {
            return;
        }

        const stack: Bracket[] = [];
        let maxDepth = 0;
        let errorCol: number | null = null;

        for (let i = 0; i < line.length; i++) {
            const char = line[i];
            const col = i + 1;

            if (OPENERS.has(char)) {
                stack.push({ char, col });
                maxDepth = Math.max(maxDepth, stack.length);
            } else if (PAIRS[char]) {
                const expectedOpener = PAIRS[char];
                if (stack.length === 0 || stack[stack.length - 1].char !== expectedOpener) {
                    errorCol = col;
                    break;
                }
                stack.pop();
            }
        }

        if (errorCol !== null) {
            process.stdout.write(`ERR ${errorCol}\n`);
        } else if (stack.length > 0) {
            // If scan ends with openers still unclosed, 
            // use the column of the most recently opened one.
            process.stdout.write(`ERR ${stack[stack.length - 1].col}\n`);
        } else {
            process.stdout.write(`OK ${maxDepth}\n`);
        }
    });

    rl.on('close', () => {
        process.exit(0);
    });
}

solve();

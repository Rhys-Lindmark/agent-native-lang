/// <reference types="node" />

import { stdin, stdout } from 'node:process';

type Command = 'E' | 'D';

function isLetter(c: string): boolean {
    return /^[A-Za-z]$/.test(c);
}

function encode(s: string): string {
    if (s.length === 0) return '';

    let result = '';
    let currentChar = s[0];
    let count = 1;

    for (let i = 1; i < s.length; i++) {
        if (s[i] === currentChar) {
            count++;
        } else {
            result += `${count}${currentChar}`;
            currentChar = s[i];
            count = 1;
        }
    }

    result += `${count}${currentChar}`;
    return result;
}

function decode(s: string): string {
    if (s.length === 0) return '';

    let result = '';
    let i = 0;

    while (i < s.length) {
        // Extract the count part
        let countStr = '';
        while (i < s.length && /\d/.test(s[i])) {
            countStr += s[i];
            i++;
        }

        // If there's no count or the count is invalid (e.g., leading zero or zero itself)
        if (countStr.length === 0 || (countStr.length > 1 && countStr[0] === '0') || countStr === '0') {
            return 'ERR';
        }

        const count = parseInt(countStr, 10);
        if (isNaN(count) || count < 1) {
            return 'ERR';
        }

        // Extract the character part
        if (i >= s.length) {
            return 'ERR'; // Missing character
        }

        const char = s[i];
        if (!isLetter(char)) {
            return 'ERR';
        }

        result += char.repeat(count);
        i++;
    }

    return result;
}

function processLine(line: string): string {
    if (line.trim() === '') return '';

    const parts = line.split(' ');
    if (parts.length !== 2) return 'ERR';

    const command = parts[0] as Command;
    const s = parts[1];

    switch (command) {
        case 'E':
            if (![...s].every(isLetter)) {
                return 'ERR';
            }
            return encode(s);
        case 'D':
            return decode(s);
        default:
            return 'ERR';
    }
}

function main() {
    let leftover = '';
    stdin.setEncoding('utf8');

    stdin.on('data', (chunk) => {
        const lines = (leftover + chunk).split('\n');
        leftover = lines.pop() || '';

        for (const line of lines) {
            const processed = processLine(line);
            if (processed !== '') {
                stdout.write(processed + '\n');
            }
        }
    });

    stdin.on('end', () => {
        if (leftover) {
            const processed = processLine(leftover);
            if (processed !== '') {
                stdout.write(processed + '\n');
            }
        }
        stdout.end();
    });
}

main();

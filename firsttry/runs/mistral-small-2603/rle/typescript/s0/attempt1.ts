import { stdin, stdout } from 'node:process';
import * as fs from 'node:fs';

function encode(s: string): string {
    if (s.length === 0) return '';
    let result = '';
    let count = 1;
    for (let i = 1; i <= s.length; i++) {
        if (i < s.length && s[i] === s[i - 1]) {
            count++;
        } else {
            result += `${count}${s[i - 1]}`;
            count = 1;
        }
    }
    return result;
}

function decode(s: string): string | null {
    let result = '';
    let i = 0;
    while (i < s.length) {
        const start = i;
        while (i < s.length && /\d/.test(s[i])) i++;
        if (i === start) return null; // No digits at start
        const numStr = s.slice(start, i);
        if (numStr.startsWith('0')) return null; // Leading zero
        const num = parseInt(numStr, 10);
        if (isNaN(num) || num < 1) return null;
        if (i >= s.length) return null; // No char after number
        const char = s[i];
        if (!/[a-zA-Z]/.test(char)) return null; // Not a letter
        result += char.repeat(num);
        i++;
    }
    return result;
}

function processLine(line: string): string {
    if (line.trim() === '') return '';
    const parts = line.split(' ');
    if (parts.length < 2) return 'ERR';
    const cmd = parts[0];
    const s = parts.slice(1).join(' ');
    if (cmd === 'E') {
        if (!/^[a-zA-Z]*$/.test(s)) return 'ERR';
        return encode(s);
    } else if (cmd === 'D') {
        const decoded = decode(s);
        return decoded === null ? 'ERR' : decoded;
    } else {
        return 'ERR';
    }
}

let buffer = '';
stdin.setEncoding('utf8');
stdin.on('data', (chunk) => {
    buffer += chunk;
    const lines = buffer.split('\n');
    buffer = lines.pop() || '';
    for (const line of lines) {
        const out = processLine(line);
        if (out !== '') stdout.write(out + '\n');
    }
});

stdin.on('end', () => {
    const out = processLine(buffer);
    if (out !== '') stdout.write(out + '\n');
    stdout.end();
});

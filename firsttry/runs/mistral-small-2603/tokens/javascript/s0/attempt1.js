#!/usr/bin/env node
'use strict';

const readline = require('readline');

function tokenizeLine(line) {
    const tokens = [];
    let pos = 0;
    const len = line.length;
    let error = null;

    function skipWhitespace() {
        while (pos < len && (line[pos] === ' ' || line[pos] === '\t')) {
            pos++;
        }
    }

    function isLetter(ch) {
        return (ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z');
    }

    function isDigit(ch) {
        return ch >= '0' && ch <= '9';
    }

    function isIdChar(ch) {
        return isLetter(ch) || isDigit(ch) || ch === '_';
    }

    function readId() {
        const start = pos;
        if (!isLetter(line[pos]) && line[pos] !== '_') {
            return null;
        }
        pos++;
        while (pos < len && isIdChar(line[pos])) {
            pos++;
        }
        return line.slice(start, pos);
    }

    function readInt() {
        const start = pos;
        if (!isDigit(line[pos])) {
            return null;
        }
        while (pos < len && isDigit(line[pos])) {
            pos++;
        }
        // Check for following letter or underscore -> error
        if (pos < len && (isLetter(line[pos]) || line[pos] === '_')) {
            error = { column: start + 1 };
            return null;
        }
        return line.slice(start, pos);
    }

    function readStr() {
        if (line[pos] !== '"') {
            return null;
        }
        const start = pos;
        pos++; // skip opening quote
        let result = '"';
        while (pos < len) {
            const ch = line[pos];
            if (ch === '"') {
                result += '"';
                pos++;
                return result;
            } else if (ch === '\\') {
                if (pos + 1 >= len) {
                    error = { column: start + 1 };
                    return null;
                }
                const next = line[pos + 1];
                if (next === '"' || next === '\\' || next === 'n' || next === 't') {
                    result += '\\' + next;
                    pos += 2;
                } else {
                    error = { column: pos + 1 };
                    return null;
                }
            } else {
                result += ch;
                pos++;
            }
        }
        // Missing closing quote
        error = { column: start + 1 };
        return null;
    }

    function readOp() {
        const twoCharOps = ['==', '!=', '<=', '>=', '&&', '||'];
        for (const op of twoCharOps) {
            if (line.startsWith(op, pos)) {
                const text = line.slice(pos, pos + op.length);
                pos += op.length;
                return text;
            }
        }
        const singleCharOps = '+-*/<>=!(){};';
        if (singleCharOps.includes(line[pos])) {
            const text = line[pos];
            pos++;
            return text;
        }
        return null;
    }

    while (pos < len) {
        skipWhitespace();
        if (pos >= len) break;

        // Try to read tokens in priority order
        let token = readStr();
        if (token !== null) {
            tokens.push(`STR:${token}`);
            continue;
        }

        token = readId();
        if (token !== null) {
            tokens.push(`ID:${token}`);
            continue;
        }

        token = readInt();
        if (token !== null) {
            tokens.push(`INT:${token}`);
            continue;
        }

        token = readOp();
        if (token !== null) {
            tokens.push(`OP:${token}`);
            continue;
        }

        // Unknown character
        error = { column: pos + 1 };
        break;
    }

    if (error) {
        return `ERR ${error.column}`;
    }
    if (tokens.length === 0) {
        return null; // empty or whitespace-only line
    }
    return tokens.join(' ');
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    if (line.trim() === '') {
        // Skip empty or whitespace-only lines
        return;
    }
    const result = tokenizeLine(line);
    if (result !== null) {
        console.log(result);
    }
});

rl.on('close', () => {
    process.exit(0);
});

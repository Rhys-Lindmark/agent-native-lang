/// <reference types="node" />

import { stdin, stdout } from 'node:process';

function main(): void {
    let input = '';
    stdin.setEncoding('utf8');
    stdin.on('data', (chunk) => {
        input += chunk;
    });
    stdin.on('end', () => {
        const lines = input.split(/\r?\n/);
        if (lines.length === 0) {
            stdout.write('\n');
            process.exit(0);
            return;
        }

        const widthLine = lines[0];
        const widthMatch = widthLine.match(/^(0*[1-9]\d*)$/);
        if (!widthMatch) {
            stdout.write('ERR\n');
            process.exit(0);
            return;
        }
        const W = parseInt(widthMatch[1], 10);
        if (W < 1 || W > 200) {
            stdout.write('ERR\n');
            process.exit(0);
            return;
        }

        const textLines = lines.slice(1);
        let output = '';
        let currentLine = '';
        let paragraphPending = false;

        for (const textLine of textLines) {
            const lineHasWord = /\S/.test(textLine);
            if (lineHasWord) {
                const words = textLine.trim().split(/[ \t]+/);
                for (const word of words) {
                    if (!word) continue;
                    const wordLength = word.length;
                    if (wordLength > W) {
                        if (currentLine === '') {
                            const parts = Math.ceil(wordLength / W);
                            for (let i = 0; i < parts; i++) {
                                const start = i * W;
                                const piece = word.slice(start, start + W);
                                output += piece + '\n';
                            }
                        } else {
                            output += currentLine + '\n';
                            currentLine = '';
                            const parts = Math.ceil(wordLength / W);
                            for (let i = 0; i < parts; i++) {
                                const start = i * W;
                                const piece = word.slice(start, start + W);
                                output += piece + '\n';
                            }
                        }
                    } else {
                        const newLine = currentLine === '' ? word : currentLine + ' ' + word;
                        if (newLine.length <= W) {
                            currentLine = newLine;
                        } else {
                            output += currentLine + '\n';
                            currentLine = word;
                        }
                    }
                }
                paragraphPending = true;
            } else {
                if (paragraphPending) {
                    output += currentLine + '\n';
                    currentLine = '';
                    output += '\n';
                    paragraphPending = false;
                }
            }
        }

        if (paragraphPending) {
            output += currentLine + '\n';
        }

        if (output.endsWith('\n\n')) {
            output = output.slice(0, -1);
        }

        stdout.write(output);
        process.exit(0);
    });
}

main();

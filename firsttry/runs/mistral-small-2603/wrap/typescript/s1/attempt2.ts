import { stdin, stdout } from 'node:process';

type Paragraph = string[];
type State = 'readWidth' | 'readParagraph' | 'skipEmpty';

const WIDTH_LINE_INDEX = 0;

function main(): void {
    const chunks: Buffer[] = [];
    stdin.on('data', (chunk) => chunks.push(chunk));
    stdin.on('end', () => {
        const input = Buffer.concat(chunks).toString('utf8');
        const lines = input.split('\n');

        if (lines.length < 1) {
            stdout.write('ERR\n');
            process.exit(0);
        }

        const widthResult = parseWidth(lines[WIDTH_LINE_INDEX]);
        if (!widthResult.valid) {
            stdout.write('ERR\n');
            process.exit(0);
        }
        const width = widthResult.width;

        const paragraphs = extractParagraphs(lines.slice(1), width);
        if (paragraphs.length === 0) {
            process.exit(0);
        }

        const wrapped = paragraphs.map((p) => wrapParagraph(p, width)).join('\n\n');
        stdout.write(wrapped + '\n');
        process.exit(0);
    });
}

function parseWidth(line: string): { valid: true; width: number } | { valid: false } {
    if (!/^[1-9]\d{0,2}$/.test(line)) {
        return { valid: false };
    }
    const num = parseInt(line, 10);
    if (num < 1 || num > 200) {
        return { valid: false };
    }
    return { valid: true, width: num };
}

function extractParagraphs(lines: string[], width: number): Paragraph[] {
    const paragraphs: Paragraph[] = [];
    let currentParagraph: Paragraph = [];

    for (const line of lines) {
        const words = line.trim().split(/\s+/).filter(Boolean);
        if (words.length > 0) {
            currentParagraph.push(...words);
        } else {
            if (currentParagraph.length > 0) {
                paragraphs.push(currentParagraph);
                currentParagraph = [];
            }
        }
    }

    if (currentParagraph.length > 0) {
        paragraphs.push(currentParagraph);
    }

    return paragraphs;
}

function wrapParagraph(words: string[], width: number): string {
    if (words.length === 0) {
        return '';
    }

    const lines: string[] = [];
    let currentLine = '';

    for (const word of words) {
        if (word.length > width) {
            if (currentLine === '') {
                // word longer than width and current line is empty: split into chunks of width
                let remaining = word;
                while (remaining.length > 0) {
                    const chunk = remaining.slice(0, width);
                    lines.push(chunk);
                    remaining = remaining.slice(width);
                }
            } else {
                // word longer than width and current line has content: start new line with first chunk
                lines.push(currentLine);
                currentLine = '';
                let remaining = word;
                while (remaining.length > 0) {
                    const chunk = remaining.slice(0, width);
                    lines.push(chunk);
                    remaining = remaining.slice(width);
                }
            }
        } else {
            const newLine = currentLine === '' ? word : `${currentLine} ${word}`;
            if (newLine.length <= width) {
                currentLine = newLine;
            } else {
                lines.push(currentLine);
                currentLine = word;
            }
        }
    }

    if (currentLine !== '') {
        lines.push(currentLine);
    }

    return lines.join('\n');
}

main();

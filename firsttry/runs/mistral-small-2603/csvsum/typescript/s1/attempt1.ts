import { createInterface } from 'node:readline';
import { stdin, stdout } from 'node:process';

type GroupValue = string;
type Sum = number;

function parseCSVField(input: string, start: number): { value: string; end: number } {
    if (start >= input.length) {
        return { value: '', end: start };
    }

    const first = input[start];
    if (first !== '"') {
        const nextComma = input.indexOf(',', start);
        const nextNewline = input.indexOf('\n', start);
        const end = nextComma < 0 ? (nextNewline < 0 ? input.length : nextNewline) : Math.min(nextComma, nextNewline);
        const value = input.slice(start, end === input.length ? end : end < 0 ? input.length : end);
        return { value, end: end < 0 ? input.length : end };
    }

    let pos = start + 1;
    let value = '';
    while (pos < input.length) {
        const ch = input[pos];
        if (ch === '"') {
            if (pos + 1 < input.length && input[pos + 1] === '"') {
                value += '"';
                pos += 2;
            } else {
                const afterQuote = pos + 1;
                const nextComma = input.indexOf(',', afterQuote);
                const nextNewline = input.indexOf('\n', afterQuote);
                const end = nextComma < 0 ? (nextNewline < 0 ? input.length : nextNewline) : Math.min(nextComma, nextNewline);
                if (end !== input.length && !['\n', ','].includes(input[end])) {
                    throw new Error('Invalid CSV');
                }
                return { value, end: end };
            }
        } else {
            value += ch;
            pos++;
        }
    }
    throw new Error('Invalid CSV');
}

function parseCSVLine(line: string): string[] {
    const fields: string[] = [];
    let pos = 0;
    while (pos < line.length) {
        const { value, end } = parseCSVField(line, pos);
        fields.push(value);
        if (end >= line.length) break;
        pos = end + 1;
    }
    return fields;
}

function main() {
    const rl = createInterface({ input: stdin, output: stdout, terminal: false });

    let headerLine = '';
    let headerNames: string[] | null = null;
    let groupColIndex = -1;
    let valueColIndex = -1;
    let sums = new Map<GroupValue, Sum>();

    rl.on('line', (line) => {
        if (headerNames === null) {
            headerLine = line;
            try {
                const fields = parseCSVLine(headerLine);
                if (fields.length === 0) throw new Error('Invalid header');
                const parts = headerLine.split(',');
                if (parts.length !== fields.length) throw new Error('Invalid header');
                headerNames = fields;
                groupColIndex = headerNames.findIndex(n => n === 'G');
                valueColIndex = headerNames.findIndex(n => n === 'V');
                if (groupColIndex < 0 || valueColIndex < 0) throw new Error('Invalid header');
                if (new Set(headerNames).size !== headerNames.length) throw new Error('Invalid header');
                if (groupColIndex === valueColIndex) throw new Error('Invalid header');
            } catch (_) {
                console.log('ERR');
                rl.close();
                return;
            }
        } else {
            if (line.trim() === '') return;
            try {
                const fields = parseCSVLine(line);
                if (fields.length !== headerNames.length) throw new Error('Invalid record');
                const group = fields[groupColIndex]!;
                const valueStr = fields[valueColIndex]!;
                if (!/^-?\d+$/.test(valueStr)) throw new Error('Invalid value');
                const value = parseInt(valueStr, 10);
                sums.set(group, (sums.get(group) || 0) + value);
            } catch (_) {
                console.log('ERR');
                rl.close();
                return;
            }
        }
    });

    rl.on('close', () => {
        if (headerNames === null) {
            console.log('ERR');
            return;
        }
        const groups = Array.from(sums.entries())
            .sort(([a], [b]) => a.localeCompare(b, 'en', { sensitivity: 'base' }));
        for (const [group, sum] of groups) {
            console.log(`${group}\t${sum}`);
        }
    });
}

main();

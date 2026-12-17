import { readFileSync } from 'node:fs';

function main(): void {
    const input = readFileSync(0, 'utf-8');

    try {
        const parsed = parse(input);
        console.log(canonicalize(parsed));
    } catch {
        console.log('ERR');
    }
}

type JsonValue = JsonObject | JsonArray | string | number | boolean | null;

type JsonObject = Record<string, JsonValue>;
type JsonArray = JsonValue[];

function parse(input: string): JsonValue {
    let pos = 0;
    const end = input.length;

    // Skip whitespace
    while (pos < end && isWhitespace(input.charCodeAt(pos))) pos++;

    if (pos >= end) throw new Error('Empty input');

    // Parse value
    const value = parseValue(input, pos);
    pos = skipWhitespace(input, pos + value.length);

    // Check for trailing garbage
    if (pos !== end) throw new Error('Trailing garbage');

    return value.value;
}

function parseValue(input: string, start: number): { value: JsonValue; length: number } {
    const c = input.charCodeAt(start);

    if (c === 0x7B) { // {
        return parseObject(input, start);
    } else if (c === 0x5B) { // [
        return parseArray(input, start);
    } else if (c === 0x22) { // "
        return parseString(input, start);
    } else if (c === 0x74 || c === 0x66 || c === 0x6E) { // t, f, n
        return parseLiteral(input, start);
    } else if (c === 0x2D || isDigit(c)) { // - or digit
        return parseNumber(input, start);
    }

    throw new Error('Invalid value');
}

function parseObject(input: string, start: number): { value: JsonObject; length: number } {
    let pos = skipWhitespace(input, start + 1);
    const obj: JsonObject = {};
    let first = true;

    if (input.charCodeAt(pos) === 0x7D) { // }
        return { value: obj, length: pos - start + 1 };
    }

    while (pos < input.length) {
        if (!first) {
            const c = input.charCodeAt(pos);
            if (c === 0x2C) { // ,
                pos = skipWhitespace(input, pos + 1);
            } else {
                throw new Error('Expected comma');
            }
        }

        // Parse key
        if (input.charCodeAt(pos) !== 0x22) throw new Error('Expected string key');
        const keyResult = parseString(input, pos);
        const key = keyResult.value as string;
        pos += keyResult.length;

        // Skip whitespace after key
        pos = skipWhitespace(input, pos);

        // Expect colon
        if (input.charCodeAt(pos) !== 0x3A) throw new Error('Expected colon');
        pos = skipWhitespace(input, pos + 1);

        // Parse value
        const valueResult = parseValue(input, pos);
        obj[key] = valueResult.value;
        pos += valueResult.length;

        first = false;
    }

    throw new Error('Unterminated object');
}

function parseArray(input: string, start: number): { value: JsonArray; length: number } {
    let pos = skipWhitespace(input, start + 1);
    const arr: JsonArray = [];
    let first = true;

    if (input.charCodeAt(pos) === 0x5D) { // ]
        return { value: arr, length: pos - start + 1 };
    }

    while (pos < input.length) {
        if (!first) {
            const c = input.charCodeAt(pos);
            if (c === 0x2C) { // ,
                pos = skipWhitespace(input, pos + 1);
            } else {
                throw new Error('Expected comma');
            }
        }

        // Parse value
        const valueResult = parseValue(input, pos);
        arr.push(valueResult.value);
        pos += valueResult.length;

        first = false;
    }

    throw new Error('Unterminated array');
}

function parseString(input: string, start: number): { value: string; length: number } {
    let pos = start + 1;
    let result = '';

    while (pos < input.length) {
        const c = input.charCodeAt(pos);

        if (c === 0x22) { // "
            return { value: result, length: pos - start + 1 };
        } else if (c === 0x5C) { // \
            pos++;
            if (pos >= input.length) throw new Error('Unterminated string');
            const next = input.charCodeAt(pos);
            let char: string;

            switch (next) {
                case 0x22: char = '"'; break;
                case 0x5C: char = '\\'; break;
                case 0x2F: char = '/'; break;
                case 0x62: char = '\b'; break;
                case 0x66: char = '\f'; break;
                case 0x6E: char = '\n'; break;
                case 0x72: char = '\r'; break;
                case 0x74: char = '\t'; break;
                case 0x75: { // uXXXX
                    if (pos + 4 >= input.length) throw new Error('Invalid escape');
                    const hex = input.slice(pos + 1, pos + 5);
                    if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new Error('Invalid escape');
                    char = String.fromCharCode(parseInt(hex, 16));
                    pos += 4;
                    break;
                }
                default:
                    throw new Error('Invalid escape');
            }

            result += char;
            pos++;
        } else if (c < 0x20) {
            throw new Error('Control character in string');
        } else {
            result += input[pos];
            pos++;
        }
    }

    throw new Error('Unterminated string');
}

function parseNumber(input: string, start: number): { value: number; length: number } {
    let pos = start;
    const len = input.length;

    // Optional minus
    if (input.charCodeAt(pos) === 0x2D) pos++;

    // Integer part
    if (input.charCodeAt(pos) === 0x30) {
        pos++;
        // Check for leading zero (invalid unless it's just "0")
        if (pos < len && isDigit(input.charCodeAt(pos))) {
            throw new Error('Leading zero');
        }
    } else {
        while (pos < len && isDigit(input.charCodeAt(pos))) pos++;
    }

    // Fraction part
    if (pos < len && input.charCodeAt(pos) === 0x2E) {
        pos++;
        if (pos >= len || !isDigit(input.charCodeAt(pos))) {
            throw new Error('Invalid number');
        }
        while (pos < len && isDigit(input.charCodeAt(pos))) pos++;
    }

    // Exponent part
    if (pos < len && (input.charCodeAt(pos) === 0x65 || input.charCodeAt(pos) === 0x45)) { // e or E
        pos++;
        if (pos < len && (input.charCodeAt(pos) === 0x2B || input.charCodeAt(pos) === 0x2D)) pos++; // + or -
        if (pos >= len || !isDigit(input.charCodeAt(pos))) throw new Error('Invalid exponent');
        while (pos < len && isDigit(input.charCodeAt(pos))) pos++;
    }

    // Return the original number string as the value (not parsed to number)
    return { value: input.slice(start, pos) as unknown as number, length: pos - start };
}

function parseLiteral(input: string, start: number): { value: boolean | null; length: number } {
    const literal = input.slice(start, start + 4);
    if (literal === 'true') {
        return { value: true, length: 4 };
    } else if (literal === 'null') {
        return { value: null, length: 4 };
    } else if (input.slice(start, start + 5) === 'false') {
        return { value: false, length: 5 };
    }
    throw new Error('Invalid literal');
}

function skipWhitespace(input: string, start: number): number {
    let pos = start;
    while (pos < input.length && isWhitespace(input.charCodeAt(pos))) pos++;
    return pos;
}

function isWhitespace(c: number): boolean {
    return c === 0x20 || c === 0x09 || c === 0x0A || c === 0x0D;
}

function isDigit(c: number): boolean {
    return c >= 0x30 && c <= 0x39;
}

function canonicalize(value: JsonValue, indent: number = 0): string {
    const indentStr = '  '.repeat(indent);

    if (value === null) {
        return 'null';
    } else if (typeof value === 'object') {
        if (Array.isArray(value)) {
            if (value.length === 0) return '[]';

            let result = '[\n';
            for (const item of value) {
                result += `${indentStr}  ${canonicalize(item, indent + 1)},\n`;
            }
            result += `${indentStr}]`;
            return result;
        } else {
            const keys = Object.keys(value).sort((a, b) => {
                // Compare UTF-16 code units
                const len = Math.min(a.length, b.length);
                for (let i = 0; i < len; i++) {
                    if (a.charCodeAt(i) !== b.charCodeAt(i)) {
                        return a.charCodeAt(i) - b.charCodeAt(i);
                    }
                }
                return a.length - b.length;
            });

            if (keys.length === 0) return '{}';

            let result = '{\n';
            for (const key of keys) {
                const item = canonicalize(value[key], indent + 1);
                result += `${indentStr}  "${escapeString(key)}": ${item},\n`;
            }
            result += `${indentStr}}`;
            return result;
        }
    } else if (typeof value === 'string') {
        return `"${escapeString(value)}"`;
    } else if (typeof value === 'number') {
        // Return the original number string
        return value;
    } else {
        return String(value);
    }
}

function escapeString(str: string): string {
    let result = '';

    for (let i = 0; i < str.length; i++) {
        const c = str.charCodeAt(i);

        if (c === 0x22) {
            result += '\\"';
        } else if (c === 0x5C) {
            result += '\\\\';
        } else if (c === 0x08) {
            result += '\\b';
        } else if (c === 0x0C) {
            result += '\\f';
        } else if (c === 0x0A) {
            result += '\\n';
        } else if (c === 0x0D) {
            result += '\\r';
        } else if (c === 0x09) {
            result += '\\t';
        } else if (c < 0x20) {
            result += `\\u${c.toString(16).padStart(4, '0')}`;
        } else if (c >= 0xD800 && c <= 0xDFFF) {
            // Check for surrogate pairs
            if (c <= 0xDBFF && i + 1 < str.length) {
                const next = str.charCodeAt(i + 1);
                if (next >= 0xDC00 && next <= 0xDFFF) {
                    result += str[i] + str[i + 1];
                    i++;
                    continue;
                }
            }
            // Unpaired surrogate
            result += `\\u${c.toString(16).padStart(4, '0')}`;
        } else {
            result += str[i];
        }
    }

    return result;
}

main();

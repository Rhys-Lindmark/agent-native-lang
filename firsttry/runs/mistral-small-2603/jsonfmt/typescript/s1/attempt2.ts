import { Buffer } from 'buffer';
import * as fs from 'fs';
import * as readline from 'readline';

type JsonValue = null | boolean | number | string | JsonObject | JsonArray;
type JsonObject = { [key: string]: JsonValue };
type JsonArray = JsonValue[];

const stdin = process.stdin;
const stdout = process.stdout;

function isControlChar(c: number): boolean {
    return c >= 0 && c <= 0x1F;
}

function isHexDigit(c: number): boolean {
    return (c >= 48 && c <= 57) || (c >= 65 && c <= 70) || (c >= 97 && c <= 102);
}

function hexToChar(hex: string): string {
    return String.fromCharCode(parseInt(hex, 16));
}

function decodeJsonString(str: string): string {
    let out = '';
    for (let i = 0; i < str.length; i++) {
        const c = str.charCodeAt(i);
        if (c === 92) { // backslash
            if (i + 1 >= str.length) return ''; // invalid
            const next = str.charCodeAt(i + 1);
            switch (next) {
                case 34: out += '"'; i++; break; // "
                case 92: out += '\\'; i++; break; // \
                case 47: out += '/'; i++; break; // /
                case 98: out += '\b'; i++; break; // b
                case 102: out += '\f'; i++; break; // f
                case 110: out += '\n'; i++; break; // n
                case 114: out += '\r'; i++; break; // r
                case 116: out += '\t'; i++; break; // t
                case 117: { // u
                    if (i + 5 > str.length) return '';
                    const hex = str.slice(i + 2, i + 6);
                    if (!isHexDigit(str.charCodeAt(i + 2)) || !isHexDigit(str.charCodeAt(i + 3)) ||
                        !isHexDigit(str.charCodeAt(i + 4)) || !isHexDigit(str.charCodeAt(i + 5))) {
                        return '';
                    }
                    const code = parseInt(hex, 16);
                    if (code >= 0xD800 && code <= 0xDBFF) { // high surrogate
                        if (i + 10 > str.length || str.charCodeAt(i + 6) !== 92 || str.charCodeAt(i + 7) !== 117) {
                            return ''; // invalid surrogate pair
                        }
                        const hex2 = str.slice(i + 8, i + 12);
                        if (!isHexDigit(str.charCodeAt(i + 8)) || !isHexDigit(str.charCodeAt(i + 9)) ||
                            !isHexDigit(str.charCodeAt(i + 10)) || !isHexDigit(str.charCodeAt(i + 11))) {
                            return '';
                        }
                        const code2 = parseInt(hex2, 16);
                        if (code2 < 0xDC00 || code2 > 0xDFFF) return '';
                        out += String.fromCharCode(code, code2);
                        i += 10;
                    } else {
                        out += String.fromCharCode(code);
                        i += 5;
                    }
                    break;
                }
                default:
                    return ''; // unknown escape
            }
        } else if (isControlChar(c)) {
            return ''; // raw control char
        } else {
            out += str[i];
        }
    }
    return out;
}

function encodeJsonString(str: string): string {
    let out = '"';
    for (let i = 0; i < str.length; i++) {
        const c = str.charCodeAt(i);
        if (c === 34) { out += '\\"'; continue; }
        if (c === 92) { out += '\\\\'; continue; }
        if (c === 8) { out += '\\b'; continue; }
        if (c === 12) { out += '\\f'; continue; }
        if (c === 10) { out += '\\n'; continue; }
        if (c === 13) { out += '\\r'; continue; }
        if (c === 9) { out += '\\t'; continue; }
        if (isControlChar(c)) {
            out += '\\u' + c.toString(16).padStart(4, '0');
            continue;
        }
        out += str[i];
    }
    out += '"';
    return out;
}

function parseNumber(str: string, start: number): { value: string, end: number } | null {
    let i = start;
    const len = str.length;
    if (i >= len) return null;
    const first = str.charCodeAt(i);
    if (first === 45) i++; // -
    if (i >= len) return null;
    const second = str.charCodeAt(i);
    if (second === 48) {
        i++;
        if (i < len) {
            const next = str.charCodeAt(i);
            if (next >= 48 && next <= 57) return null; // leading zero
            if (next === 46) { // .
                i++;
                if (i >= len || !(str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57)) return null;
                while (i < len && str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57) i++;
                if (i < len && (str.charCodeAt(i) === 101 || str.charCodeAt(i) === 69)) { // e E
                    i++;
                    if (i < len && (str.charCodeAt(i) === 43 || str.charCodeAt(i) === 45)) i++; // + -
                    if (i >= len || !(str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57)) return null;
                    while (i < len && str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57) i++;
                }
                return { value: str.slice(start, i), end: i };
            }
            if (i < len && (str.charCodeAt(i) === 101 || str.charCodeAt(i) === 69)) { // e E
                i++;
                if (i < len && (str.charCodeAt(i) === 43 || str.charCodeAt(i) === 45)) i++; // + -
                if (i >= len || !(str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57)) return null;
                while (i < len && str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57) i++;
                return { value: str.slice(start, i), end: i };
            }
        }
        return { value: '0', end: i };
    }
    if (second >= 49 && second <= 57) {
        i++;
        while (i < len && str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57) i++;
        if (i < len && str.charCodeAt(i) === 46) { // .
            i++;
            if (i >= len || !(str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57)) return null;
            while (i < len && str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57) i++;
        }
        if (i < len && (str.charCodeAt(i) === 101 || str.charCodeAt(i) === 69)) { // e E
            i++;
            if (i < len && (str.charCodeAt(i) === 43 || str.charCodeAt(i) === 45)) i++; // + -
            if (i >= len || !(str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57)) return null;
            while (i < len && str.charCodeAt(i) >= 48 && str.charCodeAt(i) <= 57) i++;
        }
        return { value: str.slice(start, i), end: i };
    }
    return null;
}

function parseJsonValue(str: string, start: number): { value: JsonValue, end: number } | null {
    let i = start;
    while (i < str.length && (str.charCodeAt(i) === 32 || str.charCodeAt(i) === 9 || str.charCodeAt(i) === 10 || str.charCodeAt(i) === 13)) i++;
    if (i >= str.length) return null;
    const c = str.charCodeAt(i);
    if (c === 123) { // {
        return parseJsonObject(str, i);
    } else if (c === 91) { // [
        return parseJsonArray(str, i);
    } else if (c === 34) { // "
        const endQuote = str.indexOf('"', i + 1);
        if (endQuote === -1) return null;
        const raw = str.slice(i, endQuote + 1);
        const decoded = decodeJsonString(str.slice(i + 1, endQuote));
        if (decoded === '') return null;
        return { value: decoded, end: endQuote + 1 };
    } else if (c === 110) { // n
        if (str.slice(i, i + 4) === 'null') return { value: null, end: i + 4 };
        return null;
    } else if (c === 116) { // t
        if (str.slice(i, i + 4) === 'true') return { value: true, end: i + 4 };
        return null;
    } else if (c === 102) { // f
        if (str.slice(i, i + 5) === 'false') return { value: false, end: i + 5 };
        return null;
    } else {
        return parseNumber(str, i);
    }
}

function parseJsonObject(str: string, start: number): { value: JsonObject, end: number } | null {
    let i = start + 1;
    const obj: JsonObject = {};
    const keys: string[] = [];
    while (i < str.length) {
        while (i < str.length && (str.charCodeAt(i) === 32 || str.charCodeAt(i) === 9 || str.charCodeAt(i) === 10 || str.charCodeAt(i) === 13)) i++;
        if (i >= str.length) return null;
        if (str.charCodeAt(i) === 125) { // }
            return { value: obj, end: i + 1 };
        }
        if (str.charCodeAt(i) !== 34) return null; // "
        const endQuote = str.indexOf('"', i + 1);
        if (endQuote === -1) return null;
        const keyRaw = str.slice(i, endQuote + 1);
        const key = decodeJsonString(str.slice(i + 1, endQuote));
        if (key === '') return null;
        i = endQuote + 1;
        while (i < str.length && (str.charCodeAt(i) === 32 || str.charCodeAt(i) === 9 || str.charCodeAt(i) === 10 || str.charCodeAt(i) === 13)) i++;
        if (i >= str.length || str.charCodeAt(i) !== 58) return null; // :
        i++;
        const parsed = parseJsonValue(str, i);
        if (!parsed) return null;
        obj[key] = parsed.value;
        i = parsed.end;
        keys.push(key);
        while (i < str.length && (str.charCodeAt(i) === 32 || str.charCodeAt(i) === 9 || str.charCodeAt(i) === 10 || str.charCodeAt(i) === 13)) i++;
        if (i >= str.length) return null;
        if (str.charCodeAt(i) === 125) { // }
            return { value: obj, end: i + 1 };
        }
        if (str.charCodeAt(i) !== 44) return null; // ,
        i++;
    }
    return null;
}

function parseJsonArray(str: string, start: number): { value: JsonArray, end: number } | null {
    let i = start + 1;
    const arr: JsonArray = [];
    while (i < str.length) {
        while (i < str.length && (str.charCodeAt(i) === 32 || str.charCodeAt(i) === 9 || str.charCodeAt(i) === 10 || str.charCodeAt(i) === 13)) i++;
        if (i >= str.length) return null;
        if (str.charCodeAt(i) === 93) { // ]
            return { value: arr, end: i + 1 };
        }
        const parsed = parseJsonValue(str, i);
        if (!parsed) return null;
        arr.push(parsed.value);
        i = parsed.end;
        while (i < str.length && (str.charCodeAt(i) === 32 || str.charCodeAt(i) === 9 || str.charCodeAt(i) === 10 || str.charCodeAt(i) === 13)) i++;
        if (i >= str.length) return null;
        if (str.charCodeAt(i) === 93) { // ]
            return { value: arr, end: i + 1 };
        }
        if (str.charCodeAt(i) !== 44) return null; // ,
        i++;
    }
    return null;
}

function canonicalizeJson(value: JsonValue, indent: number = 0): string {
    const indentStr = '  '.repeat(indent);
    if (value === null || value === true || value === false) {
        return String(value);
    } else if (typeof value === 'number') {
        return String(value);
    } else if (typeof value === 'string') {
        return encodeJsonString(value);
    } else if (Array.isArray(value)) {
        if (value.length === 0) return '[]';
        let out = '[\n';
        for (let i = 0; i < value.length; i++) {
            const item = value[i];
            if (typeof item === 'string') {
                out += indentStr + '  ' + encodeJsonString(item);
            } else {
                out += indentStr + '  ' + canonicalizeJson(item, indent + 1);
            }
            if (i < value.length - 1) out += ',';
            out += '\n';
        }
        out += indentStr + ']';
        return out;
    } else {
        const keys = Object.keys(value).sort((a, b) => a.localeCompare(b, 'en', { usage: 'sort', sensitivity: 'base' }));
        if (keys.length === 0) return '{}';
        let out = '{\n';
        for (let i = 0; i < keys.length; i++) {
            const key = keys[i];
            out += indentStr + '  ' + encodeJsonString(key) + ': ';
            const val = value[key];
            if (typeof val === 'string') {
                out += encodeJsonString(val);
            } else {
                out += canonicalizeJson(val, indent + 1);
            }
            if (i < keys.length - 1) out += ',';
            out += '\n';
        }
        out += indentStr + '}';
        return out;
    }
}

function main(): void {
    let data = '';
    const rl = readline.createInterface({
        input: stdin,
        terminal: false,
    });
    rl.on('line', (line) => {
        data += line + '\n';
    });
    rl.on('close', () => {
        // Trim trailing newline from readline
        if (data.endsWith('\n')) data = data.slice(0, -1);
        // Trim whitespace
        let start = 0;
        while (start < data.length && (data.charCodeAt(start) === 32 || data.charCodeAt(start) === 9 || data.charCodeAt(start) === 10 || data.charCodeAt(start) === 13)) start++;
        let end = data.length - 1;
        while (end >= start && (data.charCodeAt(end) === 32 || data.charCodeAt(end) === 9 || data.charCodeAt(end) === 10 || data.charCodeAt(end) === 13)) end--;
        if (start > end) {
            console.log('ERR');
            process.exit(0);
        }
        data = data.slice(start, end + 1);
        // Parse
        const parsed = parseJsonValue(data, 0);
        if (!parsed || parsed.end !== data.length) {
            console.log('ERR');
            process.exit(0);
        }
        // Output
        console.log(canonicalizeJson(parsed.value));
        process.exit(0);
    });
}

main();

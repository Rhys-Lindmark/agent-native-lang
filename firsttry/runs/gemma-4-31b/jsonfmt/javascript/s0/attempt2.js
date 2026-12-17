"use strict";

const fs = require('fs');

/**
 * The goal is to read a JSON document from stdin and print it in a canonical form.
 * We must handle strict JSON parsing, preserve number formatting, and 
 * implement specific string escape and object key sorting rules.
 */

function solve() {
    let input = '';
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.stdout.write("ERR\n");
        process.exit(0);
    }

    let pos = 0;
    const len = input.length;

    function skipWhitespace() {
        while (pos < len && (input[pos] === ' ' || input[pos] === '\t' || input[pos] === '\r' || input[pos] === '\n')) {
            pos++;
        }
    }

    function parseValue() {
        skipWhitespace();
        if (pos >= len) throw new Error("Unexpected end");

        const char = input[pos];
        if (char === '{') return parseObject();
        if (char === '[') return parseArray();
        if (char === '"') return parseString();
        if (char === 't') return parseLiteral('true', true);
        if (char === 'f') return parseLiteral('false', false);
        if (char === 'n') return parseLiteral('null', null);
        if (char === '-' || (char >= '0' && char <= '9')) return parseNumber();

        throw new Error("Invalid character");
    }

    function parseLiteral(expected, value) {
        for (let i = 0; i < expected.length; i++) {
            if (input[pos + i] !== expected[i]) throw new Error("Invalid literal");
        }
        pos += expected.length;
        return value;
    }

    function parseNumber() {
        const start = pos;
        if (input[pos] === '-') pos++;
        if (pos >= len) throw new Error("Incomplete number");

        const digit = input[pos];
        if (digit === '0') {
            pos++;
        } else if (digit >= '1' && digit <= '9') {
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        } else {
            throw new Error("Invalid number start");
        }

        if (pos < len && input[pos] === '.') {
            pos++;
            if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error("Invalid fraction");
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        }

        if (pos < len && (input[pos] === 'e' || input[pos] === 'E')) {
            pos++;
            if (pos < len && (input[pos] === '+' || input[pos] === '-')) pos++;
            if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error("Invalid exponent");
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        }

        const raw = input.substring(start, pos);
        // Use a special Symbol or a unique property to distinguish raw numbers from objects
        return { __isRawNumber: true, raw: raw };
    }

    function parseString() {
        pos++; // skip opening "
        let result = "";
        while (pos < len) {
            const char = input[pos];
            if (char === '"') {
                pos++;
                return result;
            }
            if (char === '\\') {
                pos++;
                if (pos >= len) throw new Error("Trailing backslash");
                const esc = input[pos];
                if (esc === '"') result += '"';
                else if (esc === '\\') result += '\\';
                else if (esc === '/') result += '/';
                else if (esc === 'b') result += '\b';
                else if (esc === 'f') result += '\f';
                else if (esc === 'n') result += '\n';
                else if (esc === 'r') result += '\r';
                else if (esc === 't') result += '\t';
                else if (esc === 'u') {
                    const hex = input.substring(pos + 1, pos + 5);
                    if (hex.length < 4 || !/^[0-9a-fA-F]{4}$/.test(hex)) throw new Error("Invalid unicode escape");
                    result += String.fromCharCode(parseInt(hex, 16));
                    pos += 4;
                } else {
                    throw new Error("Invalid escape");
                }
                pos++;
            } else {
                if (char < ' ') throw new Error("Control character in string");
                result += char;
                pos++;
            }
        }
        throw new Error("Unclosed string");
    }

    function parseArray() {
        pos++; // skip [
        const arr = [];
        skipWhitespace();
        if (pos < len && input[pos] === ']') {
            pos++;
            return arr;
        }
        while (true) {
            arr.push(parseValue());
            skipWhitespace();
            if (pos < len && input[pos] === ']') {
                pos++;
                return arr;
            }
            if (pos >= len || input[pos] !== ',') throw new Error("Expected comma or ]");
            pos++;
            skipWhitespace();
            if (pos < len && input[pos] === ']') throw new Error("Trailing comma");
        }
    }

    function parseObject() {
        pos++; // skip {
        const obj = {};
        skipWhitespace();
        if (pos < len && input[pos] === '}') {
            pos++;
            return obj;
        }
        while (true) {
            skipWhitespace();
            if (pos >= len || input[pos] !== '"') throw new Error("Expected key");
            const key = parseString();
            skipWhitespace();
            if (pos >= len || input[pos] !== ':') throw new Error("Expected colon");
            pos++;
            obj[key] = parseValue();
            skipWhitespace();
            if (pos < len && input[pos] === '}') {
                pos++;
                return obj;
            }
            if (pos >= len || input[pos] !== ',') throw new Error("Expected comma or }");
            pos++;
            skipWhitespace();
            if (pos < len && input[pos] === '}') throw new Error("Trailing comma");
        }
    }

    function format(val, depth) {
        const spaces = "  ".repeat(depth);
        const nextSpaces = "  ".repeat(depth + 1);

        if (val === null) return "null";
        if (val === true) return "true";
        if (val === false) return "false";
        
        if (val && typeof val === "object" && val.__isRawNumber) {
            return val.raw;
        }

        if (typeof val === "string") {
            let res = '"';
            for (let i = 0; i < val.length; i++) {
                const c = val[i];
                const code = c.charCodeAt(0);
                if (c === '"') res += '\\"';
                else if (c === '\\') res += '\\\\';
                else if (c === '\n') res += '\\n';
                else if (c === '\r') res += '\\r';
                else if (c === '\t') res += '\\t';
                else if (code < 0x20 || (code >= 0xD800 && code <= 0xDFFF)) {
                    res += '\\u' + code.toString(16).padStart(4, '0');
                } else {
                    res += c;
                }
            }
            return res + '"';
        }

        if (Array.isArray(val)) {
            if (val.length === 0) return "[]";
            let res = "[\n";
            for (let i = 0; i < val.length; i++) {
                res += nextSpaces + format(val[i], depth + 1) + (i < val.length - 1 ? "," : "") + "\n";
            }
            res += spaces + "]";
            return res;
        }

        if (typeof val === "object") {
            const keys = Object.keys(val).sort();
            if (keys.length === 0) return "{}";
            let res = "{\n";
            for (let i = 0; i < keys.length; i++) {
                const k = keys[i];
                res += nextSpaces + '"' + k + '": ' + format(val[k], depth + 1) + (i < keys.length - 1 ? "," : "") + "\n";
            }
            res += spaces + "}";
            return res;
        }
        return "";
    }

    try {
        skipWhitespace();
        const finalValue = parseValue();
        skipWhitespace();
        if (pos !== len) throw new Error("Trailing garbage");
        process.stdout.write(format(finalValue, 0) + "\n");
    } catch (e) {
        process.stdout.write("ERR\n");
    }
}

solve();

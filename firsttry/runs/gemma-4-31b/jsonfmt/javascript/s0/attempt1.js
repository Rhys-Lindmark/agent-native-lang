"use strict";

const fs = require('fs');

/**
 * The core challenge is that JSON.parse() is too lenient (e.g., allows trailing commas 
 * in some environments, doesn't preserve number formatting, doesn't allow us to 
 * detect "invalid" JSON like leading zeros easily without a custom parser).
 * 
 * However, we need the exact number strings. 
 * Strategy: 
 * 1. Use a hand-written recursive descent parser to validate the JSON strictly 
 *    according to RFC 8259 and capture raw number strings.
 * 2. Process strings to handle escapes as requested.
 * 3. Format the output according to the canonical rules.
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

        // Fractional part
        if (pos < len && input[pos] === '.') {
            pos++;
            if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error("Invalid fraction");
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        }

        // Exponent part
        if (pos < len && (input[pos] === 'e' || input[pos] === 'E')) {
            pos++;
            if (pos < len && (input[pos] === '+' || input[pos] === '-')) pos++;
            if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error("Invalid exponent");
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        }

        return input.substring(start, pos);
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

    try {
        skipWhitespace();
        const finalValue = parseValue();
        skipWhitespace();
        if (pos !== len) throw new Error("Trailing garbage");
        
        process.stdout.write(formatValue(finalValue, 0) + "\n");
    } catch (e) {
        process.stdout.write("ERR\n");
    }
}

function formatValue(val, indent) {
    if (val === null) return "null";
    if (val === true) return "true";
    if (val === false) return "false";
    if (typeof val === "string") {
        // Numbers are kept as strings from the parser, but we need to differentiate
        // between a "raw number string" and a "JSON string".
        // Actually, the parser returns raw number strings for numbers and 
        // decoded strings for strings. We can't tell them apart just by type.
        // To fix this, let's wrap numbers in an object.
    }
    return ""; 
}

// Redoing the format logic to be integrated with the types
function format(val, depth) {
    const spaces = "  ".repeat(depth);
    const nextSpaces = "  ".repeat(depth + 1);

    if (val === null) return "null";
    if (val === true) return "true";
    if (val === false) return "false";
    
    if (typeof val === "number_string") { // Custom type marker
        return val.raw;
    }

    if (typeof val === "string") {
        // Check if it's a raw number string (we'll use a wrapper)
        if (val.__isNumber) return val.raw;
        
        let res = '"';
        for (let i = 0; i < val.length; i++) {
            const c = val[i];
            if (c === '"') res += '\\"';
            else if (c === '\\') res += '\\\\';
            else if (c === '\n') res += '\\n';
            else if (c === '\r') res += '\\r';
            else if (c === '\t') res += '\\t';
            else if (c.charCodeAt(0) < 0x20 || (c.charCodeAt(0) >= 0xD800 && c.charCodeAt(0) <= 0xDFFF)) {
                res += '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0');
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
}

// Update the parser to wrap numbers
const originalSolve = solve;
function solved() {
    // Re-injecting the wrapper logic into the parser
    const fs = require('fs');
    let input = '';
    try { input = fs.readFileSync(0, 'utf8'); } catch (e) { process.stdout.write("ERR\n"); process.exit(0); }
    let pos = 0;
    const len = input.length;
    function skipWhitespace() { while (pos < len && (input[pos] === ' ' || input[pos] === '\t' || input[pos] === '\r' || input[pos] === '\n')) pos++; }
    function parseValue() {
        skipWhitespace();
        if (pos >= len) throw new Error();
        const char = input[pos];
        if (char === '{') return parseObject();
        if (char === '[') return parseArray();
        if (char === '"') return parseString();
        if (char === 't') return parseLiteral('true', true);
        if (char === 'f') return parseLiteral('false', false);
        if (char === 'n') return parseLiteral('null', null);
        if (char === '-' || (char >= '0' && char <= '9')) return parseNumber();
        throw new Error();
    }
    function parseLiteral(expected, value) {
        for (let i = 0; i < expected.length; i++) if (input[pos + i] !== expected[i]) throw new Error();
        pos += expected.length; return value;
    }
    function parseNumber() {
        const start = pos;
        if (input[pos] === '-') pos++;
        if (pos >= len) throw new Error();
        if (input[pos] === '0') pos++;
        else if (input[pos] >= '1' && input[pos] <= '9') { while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++; }
        else throw new Error();
        if (pos < len && input[pos] === '.') {
            pos++;
            if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error();
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        }
        if (pos < len && (input[pos] === 'e' || input[pos] === 'E')) {
            pos++;
            if (pos < len && (input[pos] === '+' || input[pos] === '-')) pos++;
            if (pos >= len || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error();
            while (pos < len && input[pos] >= '0' && input[pos] <= '9') pos++;
        }
        const raw = input.substring(start, pos);
        return { __isNumber: true, raw: raw };
    }
    function parseString() {
        pos++; let result = "";
        while (pos < len) {
            const char = input[pos];
            if (char === '"') { pos++; return result; }
            if (char === '\\') {
                pos++;
                if (pos >= len) throw new Error();
                const esc = input[pos];
                if (esc === '"') result += '"'; else if (esc === '\\') result += '\\'; else if (esc === '/') result += '/';
                else if (esc === 'b') result += '\b'; else if (esc === 'f') result += '\f'; else if (esc === 'n') result += '\n';
                else if (esc === 'r') result += '\r'; else if (esc === 't') result += '\t';
                else if (esc === 'u') {
                    const hex = input.substring(pos + 1, pos + 5);
                    if (hex.length < 4 || !/^[0-9a-fA-F]{4}$/.test(hex)) throw new Error();
                    result += String.fromCharCode(parseInt(hex, 16)); pos += 4;
                } else throw new Error();
                pos++;
            } else {
                if (char < ' ') throw new Error();
                result += char; pos++;
            }
        }
        throw new Error();
    }
    function parseArray() {
        pos++; const arr = []; skipWhitespace();
        if (pos < len && input[pos] === ']') { pos++; return arr; }
        while (true) {
            arr.push(parseValue()); skipWhitespace();
            if (pos < len && input[pos] === ']') { pos++; return arr; }
            if (pos >= len || input[pos] !== ',') throw new Error();
            pos++; skipWhitespace();
            if (pos < len && input[pos] === ']') throw new Error();
        }
    }
    function parseObject() {
        pos++; const obj = {}; skipWhitespace();
        if (pos < len && input[pos] === '}') { pos++; return obj; }
        while (true) {
            skipWhitespace();
            if (pos >= len || input[pos] !== '"') throw new Error();
            const key = parseString(); skipWhitespace();
            if (pos >= len || input[pos] !== ':') throw new Error();
            pos++; obj[key] = parseValue(); skipWhitespace();
            if (pos < len && input[pos] === '}') { pos++; return obj; }
            if (pos >= len || input[pos] !== ',') throw new Error();
            pos++; skipWhitespace();
            if (pos < len && input[pos] === '}') throw new Error();
        }
    }
    try {
        skipWhitespace();
        const finalValue = parseValue();
        skipWhitespace();
        if (pos !== len) throw new Error();
        process.stdout.write(format(finalValue, 0) + "\n");
    } catch (e) { process.stdout.write("ERR\n"); }
}

solved();

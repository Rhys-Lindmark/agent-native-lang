"use strict";

const fs = require('fs');

/**
 * The task requires strict JSON parsing and a specific canonical output.
 * Since we must preserve the exact text of numbers and handle specific 
 * string escaping, we need a custom parser rather than JSON.parse.
 */

function solve() {
    let input = "";
    try {
        input = fs.readFileSync(0, 'utf8');
    } catch (e) {
        process.exit(0);
    }

    let pos = 0;

    function skipWhitespace() {
        while (pos < input.length && /[\s]/.test(input[pos])) {
            pos++;
        }
    }

    function parseValue() {
        skipWhitespace();
        if (pos >= input.length) throw new Error("ERR");

        const char = input[pos];
        if (char === '{') return parseObject();
        if (char === '[') return parseArray();
        if (char === '"') return parseString();
        if (char === 't' || char === 'f' || char === 'n') return parseLiteral();
        if (char === '-' || (char >= '0' && char <= '9')) return parseNumber();

        throw new Error("ERR");
    }

    function parseObject() {
        pos++; // skip {
        skipWhitespace();
        if (pos < input.length && input[pos] === '}') {
            pos++;
            return { type: 'object', value: {} };
        }

        const obj = {};
        while (true) {
            skipWhitespace();
            if (pos >= input.length) throw new Error("ERR");
            if (input[pos] !== '"') throw new Error("ERR");

            const key = parseString().value;
            skipWhitespace();
            if (pos >= input.length || input[pos] !== ':') throw new Error("ERR");
            pos++; // skip :
            
            const val = parseValue();
            obj[key] = val;

            skipWhitespace();
            if (pos < input.length && input[pos] === '}') {
                pos++;
                break;
            }
            if (pos >= input.length || input[pos] !== ',') throw new Error("ERR");
            pos++; // skip ,
        }
        return { type: 'object', value: obj };
    }

    function parseArray() {
        pos++; // skip [
        skipWhitespace();
        if (pos < input.length && input[pos] === ']') {
            pos++;
            return { type: 'array', value: [] };
        }

        const arr = [];
        while (true) {
            const val = parseValue();
            arr.push(val);
            skipWhitespace();
            if (pos < input.length && input[pos] === ']') {
                pos++;
                break;
            }
            if (pos >= input.length || input[pos] !== ',') throw new Error("ERR");
            pos++; // skip ,
        }
        return { type: 'array', value: arr };
    }

    function parseString() {
        pos++; // skip "
        let result = "";
        while (pos < input.length) {
            const char = input[pos++];
            if (char === '"') return { type: 'string', value: result };
            if (char === '\\') {
                if (pos >= input.length) throw new Error("ERR");
                const esc = input[pos++];
                if (esc === '"') result += '"';
                else if (esc === '\\') result += '\\';
                else if (esc === '/') result += '/';
                else if (esc === 'b') result += '\b';
                else if (esc === 'f') result += '\f';
                else if (esc === 'n') result += '\n';
                else if (esc === 'r') result += '\r';
                else if (esc === 't') result += '\t';
                else if (esc === 'u') {
                    if (pos + 3 >= input.length) throw new Error("ERR");
                    const hex = input.substring(pos, pos + 4);
                    if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new Error("ERR");
                    result += String.fromCharCode(parseInt(hex, 16));
                    pos += 4;
                } else {
                    throw new Error("ERR");
                }
            } else {
                if (char < '\u0020') throw new Error("ERR");
                result += char;
            }
        }
        throw new Error("ERR");
    }

    function parseLiteral() {
        if (input.startsWith("true", pos)) { pos += 4; return { type: 'literal', value: "true" }; }
        if (input.startsWith("false", pos)) { pos += 5; return { type: 'literal', value: "false" }; }
        if (input.startsWith("null", pos)) { pos += 4; return { type: 'literal', value: "null" }; }
        throw new Error("ERR");
    }

    function parseNumber() {
        const start = pos;
        if (input[pos] === '-') pos++;
        if (input[pos] === '0') {
            pos++;
            if (pos < input.length && (input[pos] === '0' || (input[pos] >= '1' && input[pos] <= '9'))) {
                throw new Error("ERR"); // Leading zero
            }
        } else if (pos < input.length && input[pos] >= '1' && input[pos] <= '9') {
            while (pos < input.length && (input[pos] >= '0' && input[pos] <= '9')) pos++;
        } else {
            throw new Error("ERR");
        }

        if (pos < input.length && input[pos] === '.') {
            pos++;
            if (pos >= input.length || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error("ERR");
            while (pos < input.length && (input[pos] >= '0' && input[pos] <= '9')) pos++;
        }

        if (pos < input.length && (input[pos] === 'e' || input[pos] === 'E')) {
            pos++;
            if (pos < input.length && (input[pos] === '+' || input[pos] === '-')) pos++;
            if (pos >= input.length || !(input[pos] >= '0' && input[pos] <= '9')) throw new Error("ERR");
            while (pos < input.length && (input[pos] >= '0' && input[pos] <= '9')) pos++;
        }

        return { type: 'number', value: input.substring(start, pos) };
    }

    function formatString(s) {
        let res = "";
        for (let i = 0; i < s.length; i++) {
            const c = s[i];
            if (c === '"') res += '\\"';
            else if (c === '\\') res += '\\\\';
            else if (c === '\n') res += '\\n';
            else if (c === '\t') res += '\\t';
            else if (c === '\r') res += '\\r';
            else if (c < '\u0020' || (c >= '\uD800' && c <= '\uDFFF')) {
                res += '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0');
            } else {
                res += c;
            }
        }
        return `"${res}"`;
    }

    function serialize(node, indent = 0) {
        const space = "  ".repeat(indent);
        if (node.type === 'literal') return node.value;
        if (node.type === 'number') return node.value;
        if (node.type === 'string') return formatString(node.value);
        if (node.type === 'array') {
            if (node.value.length === 0) return "[]";
            let res = "[\n";
            node.value.forEach((v, i) => {
                res += `${"  ".repeat(indent + 1)}${serialize(v, indent + 1)}${i === node.value.length - 1 ? "" : ","}\n`;
            });
            res += `${space}]`;
            return res;
        }
        if (node.type === 'object') {
            const keys = Object.keys(node.value).sort();
            if (keys.length === 0) return "{}";
            let res = "{\n";
            keys.forEach((k, i) => {
                res += `${"  ".repeat(indent + 1)}${formatString(k)}: ${serialize(node.value[k], indent + 1)}${i === keys.length - 1 ? "" : ","}\n`;
            });
            res += `${space}}`;
            return res;
        }
    }

    try {
        skipWhitespace();
        const result = parseValue();
        skipWhitespace();
        if (pos !== input.length) throw new Error("ERR");
        process.stdout.write(serialize(result) + "\n");
    } catch (e) {
        process.stdout.write("ERR\n");
    }
}

solve();

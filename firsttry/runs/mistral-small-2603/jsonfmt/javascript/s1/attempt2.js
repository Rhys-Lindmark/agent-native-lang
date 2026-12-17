const fs = require('fs');

function escapeString(str) {
    let result = '';
    for (let i = 0; i < str.length; i++) {
        const c = str[i];
        switch (c) {
            case '"': result += '\\"'; break;
            case '\\': result += '\\\\'; break;
            case '\n': result += '\\n'; break;
            case '\t': result += '\\t'; break;
            case '\r': result += '\\r'; break;
            default:
                if (c < ' ') {
                    result += `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}`;
                } else if (c >= '\ud800' && c <= '\udbff' && i + 1 < str.length && str[i+1] >= '\udc00' && str[i+1] <= '\udfff') {
                    // Handle surrogate pairs
                    result += c;
                    i++;
                } else if (c >= '\ud800' && c <= '\udfff') {
                    // Unpaired surrogate
                    result += `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}`;
                } else {
                    result += c;
                }
        }
    }
    return result;
}

function canonicalize(value, indentLevel = 0) {
    const indent = '  '.repeat(indentLevel);
    if (value === null) {
        return 'null';
    } else if (value === true) {
        return 'true';
    } else if (value === false) {
        return 'false';
    } else if (typeof value === 'string') {
        return `"${escapeString(value)}"`;
    } else if (Array.isArray(value)) {
        if (value.length === 0) {
            return '[]';
        }
        let result = '[\n';
        for (let i = 0; i < value.length; i++) {
            result += indent + '  ' + canonicalize(value[i], indentLevel + 1);
            if (i < value.length - 1) {
                result += ',';
            }
            result += '\n';
        }
        result += indent + ']';
        return result;
    } else if (typeof value === 'object') {
        const keys = Object.keys(value).sort();
        if (keys.length === 0) {
            return '{}';
        }
        let result = '{\n';
        for (let i = 0; i < keys.length; i++) {
            const key = keys[i];
            result += indent + '  ' + `"${escapeString(key)}": ${canonicalize(value[key], indentLevel + 1)}`;
            if (i < keys.length - 1) {
                result += ',';
            }
            result += '\n';
        }
        result += indent + '}';
        return result;
    } else if (typeof value === 'number') {
        return value.toString();
    }
    return 'null';
}

function validateNumber(str) {
    if (str === '') return false;
    if (str === '-') return false;

    let hasDigit = false;
    let hasDot = false;
    let hasExp = false;

    for (let i = 0; i < str.length; i++) {
        const c = str[i];
        if (c >= '0' && c <= '9') {
            hasDigit = true;
        } else if (c === '.') {
            if (hasDot || hasExp) return false;
            hasDot = true;
        } else if (c === 'e' || c === 'E') {
            if (!hasDigit || hasExp) return false;
            hasExp = true;
            hasDigit = false; // exponent must have digits
        } else if (c === '+' || c === '-') {
            if (i !== (str[0] === '-' ? 1 : 0) || str[i-1] !== 'e' && str[i-1] !== 'E') {
                return false;
            }
        } else {
            return false;
        }
    }

    return hasDigit;
}

function parseJson(str) {
    let pos = 0;
    const originalNumbers = {};

    function skipWhitespace() {
        while (pos < str.length && /\s/.test(str[pos])) {
            pos++;
        }
    }

    function parseValue() {
        skipWhitespace();
        if (pos >= str.length) return null;

        const c = str[pos];
        if (c === '{') {
            return parseObject();
        } else if (c === '[') {
            return parseArray();
        } else if (c === '"') {
            return parseString();
        } else if (c === '-' || (c >= '0' && c <= '9')) {
            return parseNumber();
        } else if (str.startsWith('true', pos)) {
            pos += 4;
            return true;
        } else if (str.startsWith('false', pos)) {
            pos += 5;
            return false;
        } else if (str.startsWith('null', pos)) {
            pos += 4;
            return null;
        }
        return null;
    }

    function parseObject() {
        const obj = {};
        pos++; // skip '{'
        skipWhitespace();

        if (str[pos] === '}') {
            pos++;
            return obj;
        }

        while (pos < str.length) {
            const key = parseString();
            if (key === null) return null;

            skipWhitespace();
            if (str[pos] !== ':') return null;
            pos++;

            const value = parseValue();
            if (value === null) return null;

            obj[key] = value;

            skipWhitespace();
            if (str[pos] === '}') {
                pos++;
                return obj;
            }
            if (str[pos] !== ',') return null;
            pos++;
            skipWhitespace();
        }

        return null;
    }

    function parseArray() {
        const arr = [];
        pos++; // skip '['
        skipWhitespace();

        if (str[pos] === ']') {
            pos++;
            return arr;
        }

        while (pos < str.length) {
            const value = parseValue();
            if (value === null) return null;

            arr.push(value);

            skipWhitespace();
            if (str[pos] === ']') {
                pos++;
                return arr;
            }
            if (str[pos] !== ',') return null;
            pos++;
            skipWhitespace();
        }

        return null;
    }

    function parseString() {
        if (str[pos] !== '"') return null;
        pos++;

        let result = '';
        while (pos < str.length) {
            const c = str[pos];
            if (c === '"') {
                pos++;
                return result;
            } else if (c === '\\') {
                pos++;
                if (pos >= str.length) return null;
                const c2 = str[pos];
                pos++;
                switch (c2) {
                    case '"': result += '"'; break;
                    case '\\': result += '\\'; break;
                    case '/': result += '/'; break;
                    case 'b': result += '\b'; break;
                    case 'f': result += '\f'; break;
                    case 'n': result += '\n'; break;
                    case 'r': result += '\r'; break;
                    case 't': result += '\t'; break;
                    case 'u':
                        const hex = str.substr(pos, 4);
                        if (!/^[0-9a-fA-F]{4}$/.test(hex)) return null;
                        pos += 4;
                        result += String.fromCharCode(parseInt(hex, 16));
                        break;
                    default:
                        return null;
                }
            } else if (c < ' ') {
                return null;
            } else {
                result += c;
                pos++;
            }
        }

        return null;
    }

    function parseNumber() {
        const start = pos;
        if (str[pos] === '-') pos++;
        if (pos >= str.length) return null;

        let hasDigit = false;
        while (pos < str.length && /[0-9]/.test(str[pos])) {
            hasDigit = true;
            pos++;
        }

        if (pos < str.length && str[pos] === '.') {
            pos++;
            if (pos >= str.length || !/[0-9]/.test(str[pos])) return null;
            while (pos < str.length && /[0-9]/.test(str[pos])) {
                pos++;
            }
        }

        if (pos < str.length && (/[eE]/.test(str[pos]))) {
            pos++;
            if (pos < str.length && (/[+-]/.test(str[pos]))) pos++;
            if (pos >= str.length || !/[0-9]/.test(str[pos])) return null;
            while (pos < str.length && /[0-9]/.test(str[pos])) {
                pos++;
            }
        }

        if (!hasDigit) return null;

        const numStr = str.slice(start, pos);
        if (!validateNumber(numStr)) return null;

        // Check for leading zeros
        if (numStr.length > 1 && numStr[0] === '0' && /[0-9]/.test(numStr[1])) {
            return null;
        }

        // Store the original number string
        originalNumbers[pos] = numStr;
        return parseFloat(numStr);
    }

    const result = parseValue();
    skipWhitespace();
    if (result === null || pos !== str.length) {
        return null;
    }
    return { value: result, numbers: originalNumbers };
}

function main() {
    let input = '';
    process.stdin.on('data', chunk => input += chunk);
    process.stdin.on('end', () => {
        try {
            const parsed = parseJson(input);
            if (parsed === null) {
                process.stdout.write('ERR\n');
            } else {
                // Replace numbers in the output with their original strings
                const output = canonicalize(parsed.value).replace(/\b\d+(\.\d*)?(?:[eE][+-]?\d+)?\b/g, match => {
                    return parsed.numbers[match] || match;
                });
                process.stdout.write(output + '\n');
            }
            process.exit(0);
        } catch (e) {
            process.stdout.write('ERR\n');
            process.exit(0);
        }
    });
}

main();

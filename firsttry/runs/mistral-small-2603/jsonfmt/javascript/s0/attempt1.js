'use strict';

const fs = require('fs');

const input = fs.readFileSync(0, 'utf-8');

let pos = 0;

function error() {
  console.log('ERR');
  process.exit(0);
}

function skipWhitespace() {
  while (pos < input.length && /\s/.test(input[pos])) {
    pos++;
  }
}

function parseValue() {
  skipWhitespace();
  if (pos >= input.length) error();

  const c = input[pos];
  if (c === '{') return parseObject();
  if (c === '[') return parseArray();
  if (c === '"') return parseString();
  if (c === '-' || c === '+' || (c >= '0' && c <= '9')) return parseNumber();
  if (input.slice(pos, pos + 4) === 'true') { pos += 4; return true; }
  if (input.slice(pos, pos + 5) === 'false') { pos += 5; return false; }
  if (input.slice(pos, pos + 4) === 'null') { pos += 4; return null; }
  error();
}

function parseObject() {
  if (input[pos] !== '{') error();
  pos++;
  const obj = {};
  skipWhitespace();
  if (input[pos] === '}') {
    pos++;
    return obj;
  }
  while (true) {
    const key = parseString();
    skipWhitespace();
    if (input[pos] !== ':') error();
    pos++;
    const value = parseValue();
    obj[key] = value;
    skipWhitespace();
    if (input[pos] === '}') {
      pos++;
      return obj;
    }
    if (input[pos] !== ',') error();
    pos++;
    skipWhitespace();
  }
}

function parseArray() {
  if (input[pos] !== '[') error();
  pos++;
  const arr = [];
  skipWhitespace();
  if (input[pos] === ']') {
    pos++;
    return arr;
  }
  while (true) {
    const value = parseValue();
    arr.push(value);
    skipWhitespace();
    if (input[pos] === ']') {
      pos++;
      return arr;
    }
    if (input[pos] !== ',') error();
    pos++;
    skipWhitespace();
  }
}

function parseString() {
  if (input[pos] !== '"') error();
  pos++;
  let str = '';
  while (pos < input.length && input[pos] !== '"') {
    const c = input[pos];
    if (c === '\\') {
      pos++;
      if (pos >= input.length) error();
      const d = input[pos];
      pos++;
      switch (d) {
        case '"': str += '"'; break;
        case '\\': str += '\\'; break;
        case '/': str += '/'; break;
        case 'b': str += '\b'; break;
        case 'f': str += '\f'; break;
        case 'n': str += '\n'; break;
        case 'r': str += '\r'; break;
        case 't': str += '\t'; break;
        case 'u':
          if (pos + 4 > input.length) error();
          const hex = input.slice(pos, pos + 4);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) error();
          const code = parseInt(hex, 16);
          if (code >= 0xD800 && code <= 0xDBFF) {
            // surrogate pair
            if (pos + 6 > input.length || input[pos + 4] !== '\\' || input[pos + 5] !== 'u') error();
            const hex2 = input.slice(pos + 6, pos + 10);
            if (!/^[0-9a-fA-F]{4}$/.test(hex2)) error();
            const code2 = parseInt(hex2, 16);
            if (code2 < 0xDC00 || code2 > 0xDFFF) error();
            str += String.fromCharCode(code, code2);
            pos += 10;
          } else {
            str += String.fromCharCode(code);
            pos += 4;
          }
          break;
        default: error();
      }
    } else {
      const cp = input.codePointAt(pos);
      if (cp === undefined) error();
      if (cp >= 0x20 && cp <= 0x7F) {
        str += input[pos];
        pos++;
      } else if (cp < 0x20 || (cp >= 0xD800 && cp <= 0xDFFF)) {
        error();
      } else {
        const s = input[pos];
        if (s.length === 2) {
          str += s;
          pos++;
        } else {
          str += s;
          pos++;
        }
      }
    }
  }
  if (pos >= input.length || input[pos] !== '"') error();
  pos++;
  return str;
}

function parseNumber() {
  const start = pos;
  if (input[pos] === '+' || input[pos] === '-') pos++;
  if (pos >= input.length) error();
  if (input[pos] === '0') {
    pos++;
    if (pos < input.length && /[0-9]/.test(input[pos])) error();
  } else if (/[1-9]/.test(input[pos])) {
    pos++;
    while (pos < input.length && /[0-9]/.test(input[pos])) pos++;
  } else {
    error();
  }
  if (pos < input.length && input[pos] === '.') {
    pos++;
    if (pos >= input.length || !/[0-9]/.test(input[pos])) error();
    while (pos < input.length && /[0-9]/.test(input[pos])) pos++;
  }
  if (pos < input.length && /[eE]/.test(input[pos])) {
    pos++;
    if (pos < input.length && /[+-]/.test(input[pos])) pos++;
    if (pos >= input.length || !/[0-9]/.test(input[pos])) error();
    while (pos < input.length && /[0-9]/.test(input[pos])) pos++;
  }
  if (pos < input.length && /[^0-9.eE+-]/.test(input[pos])) error();
  const numStr = input.slice(start, pos);
  // Validate number format
  if (numStr === '-0') return -0;
  if (numStr === '+0') return 0;
  return Number(numStr);
}

function stringify(value, indent = 0) {
  const indentStr = ' '.repeat(indent);
  if (value === null) return 'null';
  if (value === true) return 'true';
  if (value === false) return 'false';
  if (typeof value === 'number') {
    // Preserve original text for numbers
    const text = Object.is(value, -0) ? '-0' : String(value);
    if (text === 'Infinity' || text === '-Infinity' || text === 'NaN') error();
    return text;
  }
  if (typeof value === 'string') {
    let escaped = '';
    for (let i = 0; i < value.length; i++) {
      const c = value[i];
      switch (c) {
        case '"': escaped += '\\"'; break;
        case '\\': escaped += '\\\\'; break;
        case '\n': escaped += '\\n'; break;
        case '\t': escaped += '\\t'; break;
        case '\r': escaped += '\\r'; break;
        default:
          const cp = c.codePointAt(0);
          if (cp < 0x20 || (cp >= 0xD800 && cp <= 0xDFFF)) {
            escaped += `\\u${cp.toString(16).padStart(4, '0')}`;
          } else {
            escaped += c;
          }
      }
    }
    return `"${escaped}"`;
  }
  if (Array.isArray(value)) {
    if (value.length === 0) return '[]';
    let result = '[\n';
    for (let i = 0; i < value.length; i++) {
      result += indentStr + '  ' + stringify(value[i], indent + 2);
      if (i < value.length - 1) result += ',';
      result += '\n';
    }
    result += indentStr + ']';
    return result;
  }
  if (typeof value === 'object') {
    const keys = Object.keys(value).sort((a, b) => {
      const a1 = a.codePointAt(0) || 0;
      const b1 = b.codePointAt(0) || 0;
      return a1 - b1;
    });
    if (keys.length === 0) return '{}';
    let result = '{\n';
    for (let i = 0; i < keys.length; i++) {
      const key = keys[i];
      result += indentStr + '  ' + stringify(key, indent + 2) + ': ' + stringify(value[key], indent + 2);
      if (i < keys.length - 1) result += ',';
      result += '\n';
    }
    result += indentStr + '}';
    return result;
  }
  error();
}

try {
  const value = parseValue();
  skipWhitespace();
  if (pos !== input.length) error();
  console.log(stringify(value));
} catch (e) {
  error();
}

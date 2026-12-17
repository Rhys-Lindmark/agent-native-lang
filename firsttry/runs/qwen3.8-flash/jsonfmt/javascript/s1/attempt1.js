'use strict';

const fs = require('fs');

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    process.stdout.write('ERR\n');
    return;
  }

  const parser = new Parser(input);
  try {
    const result = parser.parse();
    if (!result.ok) {
      process.stdout.write('ERR\n');
      return;
    }
    // Check for trailing garbage
    if (parser.pos < parser.text.length) {
      process.stdout.write('ERR\n');
      return;
    }
    const output = serialize(result.value, 0);
    process.stdout.write(output + '\n');
  } catch (e) {
    process.stdout.write('ERR\n');
  }
}

class Parser {
  constructor(text) {
    this.text = text;
    this.pos = 0;
  }

  skipWhitespace() {
    while (this.pos < this.text.length) {
      const ch = this.text[this.pos];
      if (ch === ' ' || ch === '\t' || ch === '\r' || ch === '\n') {
        this.pos++;
      } else {
        break;
      }
    }
  }

  parse() {
    this.skipWhitespace();
    if (this.pos >= this.text.length) {
      return { ok: false };
    }
    const result = this.parseValue();
    if (!result.ok) {
      return result;
    }
    this.skipWhitespace();
    return { ok: true, value: result.value };
  }

  parseValue() {
    this.skipWhitespace();
    if (this.pos >= this.text.length) {
      return { ok: false };
    }
    const ch = this.text[this.pos];
    if (ch === '{') {
      return this.parseObject();
    } else if (ch === '[') {
      return this.parseArray();
    } else if (ch === '"') {
      return this.parseString();
    } else if (ch === 't') {
      return this.parseLiteral('true', true);
    } else if (ch === 'f') {
      return this.parseLiteral('false', false);
    } else if (ch === 'n') {
      return this.parseLiteral('null', null);
    } else if (ch === '-' || (ch >= '0' && ch <= '9')) {
      return this.parseNumber();
    } else {
      return { ok: false };
    }
  }

  parseLiteral(expected, value) {
    if (this.text.substr(this.pos, expected.length) !== expected) {
      return { ok: false };
    }
    this.pos += expected.length;
    return { ok: true, value };
  }

  parseNumber() {
    const start = this.pos;
    // Optional minus
    if (this.text[this.pos] === '-') {
      this.pos++;
    }
    // Integer part
    if (this.pos >= this.text.length) {
      return { ok: false };
    }
    const ch = this.text[this.pos];
    if (ch === '0') {
      this.pos++;
      // After leading zero, next char must not be a digit
      if (this.pos < this.text.length) {
        const next = this.text[this.pos];
        if (next >= '0' && next <= '9') {
          return { ok: false };
        }
      }
    } else if (ch >= '1' && ch <= '9') {
      while (this.pos < this.text.length) {
        const c = this.text[this.pos];
        if (c >= '0' && c <= '9') {
          this.pos++;
        } else {
          break;
        }
      }
    } else {
      return { ok: false };
    }
    // Fractional part
    if (this.pos < this.text.length && this.text[this.pos] === '.') {
      this.pos++;
      if (this.pos >= this.text.length) {
        return { ok: false };
      }
      const fc = this.text[this.pos];
      if (!(fc >= '0' && fc <= '9')) {
        return { ok: false };
      }
      while (this.pos < this.text.length) {
        const c = this.text[this.pos];
        if (c >= '0' && c <= '9') {
          this.pos++;
        } else {
          break;
        }
      }
    }
    // Exponent part
    if (this.pos < this.text.length && (this.text[this.pos] === 'e' || this.text[this.pos] === 'E')) {
      this.pos++;
      if (this.pos < this.text.length && (this.text[this.pos] === '+' || this.text[this.pos] === '-')) {
        this.pos++;
      }
      if (this.pos >= this.text.length) {
        return { ok: false };
      }
      const ec = this.text[this.pos];
      if (!(ec >= '0' && ec <= '9')) {
        return { ok: false };
      }
      while (this.pos < this.text.length) {
        const c = this.text[this.pos];
        if (c >= '0' && c <= '9') {
          this.pos++;
        } else {
          break;
        }
      }
    }
    const numStr = this.text.substring(start, this.pos);
    // Validate it's a proper number by checking it parses correctly
    // We already did structural validation, so just store the string
    return { ok: true, value: { type: 'number', str: numStr } };
  }

  parseString() {
    if (this.text[this.pos] !== '"') {
      return { ok: false };
    }
    this.pos++; // skip opening quote
    let result = '';
    while (this.pos < this.text.length) {
      const ch = this.text[this.pos];
      if (ch === '"') {
        this.pos++; // skip closing quote
        return { ok: true, value: { type: 'string', str: result } };
      } else if (ch === '\\') {
        this.pos++;
        if (this.pos >= this.text.length) {
          return { ok: false };
        }
        const esc = this.text[this.pos];
        if (esc === '"' || esc === '\\' || esc === '/') {
          result += esc;
          this.pos++;
        } else if (esc === 'b') {
          result += '\b';
          this.pos++;
        } else if (esc === 'f') {
          result += '\f';
          this.pos++;
        } else if (esc === 'n') {
          result += '\n';
          this.pos++;
        } else if (esc === 'r') {
          result += '\r';
          this.pos++;
        } else if (esc === 't') {
          result += '\t';
          this.pos++;
        } else if (esc === 'u') {
          this.pos++;
          if (this.pos + 4 > this.text.length) {
            return { ok: false };
          }
          const hex = this.text.substr(this.pos, 4);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) {
            return { ok: false };
          }
          const code = parseInt(hex, 16);
          result += String.fromCharCode(code);
          this.pos += 4;
        } else {
          return { ok: false };
        }
      } else if (ch.charCodeAt(0) < 0x20) {
        // Raw control character in string is invalid
        return { ok: false };
      } else {
        result += ch;
        this.pos++;
      }
    }
    // Unterminated string
    return { ok: false };
  }

  parseObject() {
    if (this.text[this.pos] !== '{') {
      return { ok: false };
    }
    this.pos++; // skip {
    const members = [];
    this.skipWhitespace();
    if (this.pos < this.text.length && this.text[this.pos] === '}') {
      this.pos++;
      return { ok: true, value: { type: 'object', members } };
    }
    while (true) {
      this.skipWhitespace();
      if (this.pos >= this.text.length || this.text[this.pos] !== '"') {
        return { ok: false };
      }
      const keyResult = this.parseString();
      if (!keyResult.ok) {
        return keyResult;
      }
      const key = keyResult.value.str;
      this.skipWhitespace();
      if (this.pos >= this.text.length || this.text[this.pos] !== ':') {
        return { ok: false };
      }
      this.pos++; // skip :
      this.skipWhitespace();
      const valResult = this.parseValue();
      if (!valResult.ok) {
        return valResult;
      }
      members.push({ key, value: valResult.value });
      this.skipWhitespace();
      if (this.pos >= this.text.length) {
        return { ok: false };
      }
      if (this.text[this.pos] === ',') {
        this.pos++;
        continue;
      } else if (this.text[this.pos] === '}') {
        this.pos++;
        break;
      } else {
        return { ok: false };
      }
    }
    return { ok: true, value: { type: 'object', members } };
  }

  parseArray() {
    if (this.text[this.pos] !== '[') {
      return { ok: false };
    }
    this.pos++; // skip [
    const elements = [];
    this.skipWhitespace();
    if (this.pos < this.text.length && this.text[this.pos] === ']') {
      this.pos++;
      return { ok: true, value: { type: 'array', elements } };
    }
    while (true) {
      this.skipWhitespace();
      const valResult = this.parseValue();
      if (!valResult.ok) {
        return valResult;
      }
      elements.push(valResult.value);
      this.skipWhitespace();
      if (this.pos >= this.text.length) {
        return { ok: false };
      }
      if (this.text[this.pos] === ',') {
        this.pos++;
        continue;
      } else if (this.text[this.pos] === ']') {
        this.pos++;
        break;
      } else {
        return { ok: false };
      }
    }
    return { ok: true, value: { type: 'array', elements } };
  }
}

function serialize(value, indentLevel) {
  const indent = '  '.repeat(indentLevel);
  const childIndent = '  '.repeat(indentLevel + 1);

  switch (value.type) {
    case 'number':
      return value.str;
    case 'string':
      return encodeString(value.str);
    case 'true':
      return 'true';
    case 'false':
      return 'false';
    case 'null':
      return 'null';
    case 'object': {
      if (value.members.length === 0) {
        return '{}';
      }
      // Build map with last value winning
      const map = new Map();
      for (const m of value.members) {
        map.set(m.key, m.value);
      }
      // Sort keys by UTF-16 code units (default JS sort on strings)
      const keys = Array.from(map.keys());
      keys.sort();
      const lines = [];
      for (let i = 0; i < keys.length; i++) {
        const k = keys[i];
        const v = map.get(k);
        const encodedKey = encodeString(k);
        const serializedVal = serialize(v, indentLevel + 1);
        const line = childIndent + encodedKey + ': ' + serializedVal;
        if (i < keys.length - 1) {
          lines.push(line + ',');
        } else {
          lines.push(line);
        }
      }
      return '{\n' + lines.join('\n') + '\n' + indent + '}';
    }
    case 'array': {
      if (value.elements.length === 0) {
        return '[]';
      }
      const lines = [];
      for (let i = 0; i < value.elements.length; i++) {
        const elem = value.elements[i];
        const serializedElem = serialize(elem, indentLevel + 1);
        const line = childIndent + serializedElem;
        if (i < value.elements.length - 1) {
          lines.push(line + ',');
        } else {
          lines.push(line);
        }
      }
      return '[\n' + lines.join('\n') + '\n' + indent + ']';
    }
    default:
      throw new Error('Unknown type');
  }
}

function encodeString(str) {
  let result = '"';
  for (let i = 0; i < str.length; i++) {
    const ch = str[i];
    const code = str.charCodeAt(i);
    if (code === 0x22) { // "
      result += '\\"';
    } else if (code === 0x5C) { // \
      result += '\\\\';
    } else if (code === 0x08) { // backspace
      result += '\\b';
    } else if (code === 0x0C) { // form feed
      result += '\\f';
    } else if (code === 0x0A) { // newline
      result += '\\n';
    } else if (code === 0x0D) { // carriage return
      result += '\\r';
    } else if (code === 0x09) { // tab
      result += '\\t';
    } else if (code < 0x20) {
      // Other control characters below U+0020
      const hex = code.toString(16).padStart(4, '0');
      result += '\\u' + hex;
    } else if (code >= 0xD800 && code <= 0xDBFF) {
      // High surrogate - check if followed by low surrogate
      if (i + 1 < str.length) {
        const nextCode = str.charCodeAt(i + 1);
        if (nextCode >= 0xDC00 && nextCode <= 0xDFFF) {
          // Valid surrogate pair - emit both as themselves (they are non-ASCII)
          result += ch;
          result += str[i + 1];
          i++; // skip next
        } else {
          // Unpaired high surrogate
          const hex = code.toString(16).padStart(4, '0');
          result += '\\u' + hex;
        }
      } else {
        // Unpaired high surrogate at end
        const hex = code.toString(16).padStart(4, '0');
        result += '\\u' + hex;
      }
    } else if (code >= 0xDC00 && code <= 0xDFFF) {
      // Low surrogate without preceding high surrogate - unpaired
      const hex = code.toString(16).padStart(4, '0');
      result += '\\u' + hex;
    } else {
      // All other characters including / and non-ASCII are printed as themselves
      result += ch;
    }
  }
  result += '"';
  return result;
}

main();

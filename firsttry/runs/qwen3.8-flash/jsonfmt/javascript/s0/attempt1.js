'use strict';

const fs = require('fs');

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    console.log('ERR');
    process.exit(0);
  }

  const parser = new JSONParser(input);
  let result;
  try {
    result = parser.parse();
  } catch (e) {
    console.log('ERR');
    process.exit(0);
    return;
  }

  if (!result.success) {
    console.log('ERR');
    process.exit(0);
    return;
  }

  const output = format(result.value, 0);
  process.stdout.write(output + '\n');
}

class JSONParser {
  constructor(text) {
    this.text = text;
    this.pos = 0;
  }

  parse() {
    this.skipWhitespace();
    if (this.pos >= this.text.length) {
      return { success: false };
    }
    const value = this.parseValue();
    if (value === undefined) {
      return { success: false };
    }
    this.skipWhitespace();
    if (this.pos !== this.text.length) {
      return { success: false };
    }
    return { success: true, value: value };
  }

  skipWhitespace() {
    while (this.pos < this.text.length) {
      const c = this.text[this.pos];
      if (c === ' ' || c === '\t' || c === '\r' || c === '\n') {
        this.pos++;
      } else {
        break;
      }
    }
  }

  parseValue() {
    if (this.pos >= this.text.length) return undefined;
    const c = this.text[this.pos];
    if (c === '{') return this.parseObject();
    if (c === '[') return this.parseArray();
    if (c === '"') return this.parseString();
    if (c === '-' || (c >= '0' && c <= '9')) return this.parseNumber();
    if (c === 't') return this.parseTrue();
    if (c === 'f') return this.parseFalse();
    if (c === 'n') return this.parseNull();
    return undefined;
  }

  parseTrue() {
    if (this.text.startsWith('true', this.pos)) {
      this.pos += 4;
      return true;
    }
    return undefined;
  }

  parseFalse() {
    if (this.text.startsWith('false', this.pos)) {
      this.pos += 5;
      return false;
    }
    return undefined;
  }

  parseNull() {
    if (this.text.startsWith('null', this.pos)) {
      this.pos += 4;
      return null;
    }
    return undefined;
  }

  parseNumber() {
    const start = this.pos;
    // Optional minus
    if (this.text[this.pos] === '-') {
      this.pos++;
    }
    // Integer part
    if (this.pos >= this.text.length) return undefined;
    const firstDigit = this.text[this.pos];
    if (firstDigit === '0') {
      this.pos++;
      // After leading zero, next char must not be a digit
      if (this.pos < this.text.length && this.isDigit(this.text[this.pos])) {
        return undefined;
      }
    } else if (firstDigit >= '1' && firstDigit <= '9') {
      while (this.pos < this.text.length && this.isDigit(this.text[this.pos])) {
        this.pos++;
      }
    } else {
      return undefined;
    }
    // Fraction
    if (this.pos < this.text.length && this.text[this.pos] === '.') {
      this.pos++;
      if (this.pos >= this.text.length || !this.isDigit(this.text[this.pos])) {
        return undefined;
      }
      while (this.pos < this.text.length && this.isDigit(this.text[this.pos])) {
        this.pos++;
      }
    }
    // Exponent
    if (this.pos < this.text.length && (this.text[this.pos] === 'e' || this.text[this.pos] === 'E')) {
      this.pos++;
      if (this.pos < this.text.length && (this.text[this.pos] === '+' || this.text[this.pos] === '-')) {
        this.pos++;
      }
      if (this.pos >= this.text.length || !this.isDigit(this.text[this.pos])) {
        return undefined;
      }
      while (this.pos < this.text.length && this.isDigit(this.text[this.pos])) {
        this.pos++;
      }
    }
    const numStr = this.text.slice(start, this.pos);
    return { type: 'number', raw: numStr };
  }

  isDigit(c) {
    return c >= '0' && c <= '9';
  }

  parseString() {
    if (this.text[this.pos] !== '"') return undefined;
    this.pos++;
    let chars = [];
    while (this.pos < this.text.length) {
      const c = this.text[this.pos];
      if (c === '"') {
        this.pos++;
        return chars.join('');
      }
      if (c === '\\') {
        this.pos++;
        if (this.pos >= this.text.length) return undefined;
        const esc = this.text[this.pos];
        if (esc === '"' || esc === '\\' || esc === '/') {
          chars.push(esc);
          this.pos++;
        } else if (esc === 'b') {
          chars.push('\b');
          this.pos++;
        } else if (esc === 'f') {
          chars.push('\f');
          this.pos++;
        } else if (esc === 'n') {
          chars.push('\n');
          this.pos++;
        } else if (esc === 'r') {
          chars.push('\r');
          this.pos++;
        } else if (esc === 't') {
          chars.push('\t');
          this.pos++;
        } else if (esc === 'u') {
          this.pos++;
          if (this.pos + 4 > this.text.length) return undefined;
          const hex = this.text.slice(this.pos, this.pos + 4);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) return undefined;
          const code = parseInt(hex, 16);
          this.pos += 4;
          // Check for surrogate pair
          if (code >= 0xD800 && code <= 0xDBFF) {
            // High surrogate, expect low surrogate
            if (this.pos + 2 <= this.text.length && this.text[this.pos] === '\\' && this.text[this.pos + 1] === 'u') {
              this.pos += 2;
              if (this.pos + 4 > this.text.length) return undefined;
              const hex2 = this.text.slice(this.pos, this.pos + 4);
              if (!/^[0-9a-fA-F]{4}$/.test(hex2)) return undefined;
              const code2 = parseInt(hex2, 16);
              this.pos += 4;
              if (code2 >= 0xDC00 && code2 <= 0xDFFF) {
                chars.push(String.fromCharCode(code, code2));
              } else {
                // Not a valid low surrogate, just push the high surrogate as-is
                chars.push(String.fromCharCode(code));
                // We already consumed the second \uXXXX but it wasn't a valid pair
                // Actually we need to re-parse? No, we consumed it. Just add the first surrogate.
                // But wait - if it's not a valid low surrogate, the second escape sequence was parsed but doesn't form a pair.
                // The spec says unpaired surrogates become \uXXXX in output. So we should store them separately.
                // Let me reconsider: we have a high surrogate followed by something that isn't a low surrogate via \u.
                // In that case, the high surrogate is unpaired. What about the second character? It was a valid \uXXXX escape.
                // So we have two separate characters: the high surrogate and whatever the second escape decoded to.
                chars.push(String.fromCharCode(code2));
              }
            } else {
              // Unpaired high surrogate
              chars.push(String.fromCharCode(code));
            }
          } else if (code >= 0xDC00 && code <= 0xDFFF) {
            // Low surrogate without preceding high surrogate - unpaired
            chars.push(String.fromCharCode(code));
          } else {
            chars.push(String.fromCharCode(code));
          }
        } else {
          return undefined;
        }
      } else {
        // Check for control characters (raw)
        const cp = c.codePointAt(0);
        if (cp < 0x20) {
          return undefined;
        }
        chars.push(c);
        this.pos++;
      }
    }
    return undefined; // Unterminated string
  }

  parseObject() {
    if (this.text[this.pos] !== '{') return undefined;
    this.pos++;
    this.skipWhitespace();
    const obj = {};
    if (this.pos < this.text.length && this.text[this.pos] === '}') {
      this.pos++;
      return { type: 'object', properties: obj };
    }
    while (true) {
      this.skipWhitespace();
      if (this.pos >= this.text.length) return undefined;
      if (this.text[this.pos] !== '"') return undefined;
      const key = this.parseString();
      if (key === undefined) return undefined;
      this.skipWhitespace();
      if (this.pos >= this.text.length || this.text[this.pos] !== ':') return undefined;
      this.pos++;
      this.skipWhitespace();
      const value = this.parseValue();
      if (value === undefined) return undefined;
      obj[key] = value;
      this.skipWhitespace();
      if (this.pos >= this.text.length) return undefined;
      if (this.text[this.pos] === ',') {
        this.pos++;
        continue;
      }
      if (this.text[this.pos] === '}') {
        this.pos++;
        return { type: 'object', properties: obj };
      }
      return undefined;
    }
  }

  parseArray() {
    if (this.text[this.pos] !== '[') return undefined;
    this.pos++;
    this.skipWhitespace();
    const arr = [];
    if (this.pos < this.text.length && this.text[this.pos] === ']') {
      this.pos++;
      return { type: 'array', elements: arr };
    }
    while (true) {
      this.skipWhitespace();
      const value = this.parseValue();
      if (value === undefined) return undefined;
      arr.push(value);
      this.skipWhitespace();
      if (this.pos >= this.text.length) return undefined;
      if (this.text[this.pos] === ',') {
        this.pos++;
        continue;
      }
      if (this.text[this.pos] === ']') {
        this.pos++;
        return { type: 'array', elements: arr };
      }
      return undefined;
    }
  }
}

function format(value, indentLevel) {
  const indent = '  '.repeat(indentLevel);
  const childIndent = '  '.repeat(indentLevel + 1);

  if (value === null) {
    return 'null';
  }
  if (typeof value === 'boolean') {
    return value ? 'true' : 'false';
  }
  if (typeof value === 'string') {
    return encodeString(value);
  }
  if (typeof value === 'number') {
    return String(value);
  }
  if (typeof value === 'object' && value.type === 'number') {
    return value.raw;
  }
  if (typeof value === 'object' && value.type === 'object') {
    const keys = Object.keys(value.properties);
    if (keys.length === 0) {
      return '{}';
    }
    keys.sort();
    const lines = [];
    lines.push('{');
    for (let i = 0; i < keys.length; i++) {
      const key = keys[i];
      const val = value.properties[key];
      const encodedKey = encodeString(key);
      const formattedVal = format(val, indentLevel + 1);
      if (i < keys.length - 1) {
        lines.push(childIndent + encodedKey + ': ' + formattedVal + ',');
      } else {
        lines.push(childIndent + encodedKey + ': ' + formattedVal);
      }
    }
    lines.push(indent + '}');
    return lines.join('\n');
  }
  if (typeof value === 'object' && value.type === 'array') {
    const elems = value.elements;
    if (elems.length === 0) {
      return '[]';
    }
    const lines = [];
    lines.push('[');
    for (let i = 0; i < elems.length; i++) {
      const elem = elems[i];
      const formattedElem = format(elem, indentLevel + 1);
      if (i < elems.length - 1) {
        lines.push(childIndent + formattedElem + ',');
      } else {
        lines.push(childIndent + formattedElem);
      }
    }
    lines.push(indent + ']');
    return lines.join('\n');
  }
  return '';
}

function encodeString(str) {
  let result = '"';
  for (let i = 0; i < str.length; i++) {
    const c = str[i];
    const cp = c.codePointAt(0);
    if (c === '"') {
      result += '\\"';
    } else if (c === '\\') {
      result += '\\\\';
    } else if (c === '\n') {
      result += '\\n';
    } else if (c === '\t') {
      result += '\\t';
    } else if (c === '\r') {
      result += '\\r';
    } else if (cp < 0x20) {
      result += '\\u' + padHex(cp);
    } else if (isSurrogatePair(str, i)) {
      // This is a high surrogate followed by a low surrogate - keep as is
      result += c;
    } else if (isHighSurrogate(cp) && !hasFollowingLowSurrogate(str, i)) {
      // Unpaired high surrogate
      result += '\\u' + padHex(cp);
    } else if (isLowSurrogate(cp) && !isPrecededByHighSurrogate(str, i)) {
      // Unpaired low surrogate
      result += '\\u' + padHex(cp);
    } else {
      result += c;
    }
  }
  result += '"';
  return result;
}

function padHex(n) {
  let s = n.toString(16).toLowerCase();
  while (s.length < 4) {
    s = '0' + s;
  }
  return s;
}

function isHighSurrogate(cp) {
  return cp >= 0xD800 && cp <= 0xDBFF;
}

function isLowSurrogate(cp) {
  return cp >= 0xDC00 && cp <= 0xDFFF;
}

function isSurrogatePair(str, i) {
  if (i + 1 >= str.length) return false;
  const cp1 = str.charCodeAt(i);
  const cp2 = str.charCodeAt(i + 1);
  return isHighSurrogate(cp1) && isLowSurrogate(cp2);
}

function hasFollowingLowSurrogate(str, i) {
  if (i + 1 >= str.length) return false;
  const cp2 = str.charCodeAt(i + 1);
  return isLowSurrogate(cp2);
}

function isPrecededByHighSurrogate(str, i) {
  if (i === 0) return false;
  const cp1 = str.charCodeAt(i - 1);
  return isHighSurrogate(cp1);
}

main();

import * as fs from 'fs';

// Read all stdin synchronously (no top-level await allowed in CJS)
let input: string;
try {
  input = fs.readFileSync(0, 'utf8');
} catch {
  console.log('ERR');
  process.exit(0);
}

// --- Tokenizer & Parser for strict RFC 8259 JSON ---

interface JsonValue {
  type: 'object' | 'array' | 'string' | 'number' | 'boolean' | 'null';
  value?: any;
  rawNumberText?: string; // preserve original number text
}

class ParseError extends Error {}

function parseJson(input: string): JsonValue {
  let pos = 0;

  function skipWhitespace(): void {
    while (pos < input.length && (input[pos] === ' ' || input[pos] === '\t' || input[pos] === '\r' || input[pos] === '\n')) {
      pos++;
    }
  }

  function peek(): string | undefined {
    return pos < input.length ? input[pos] : undefined;
  }

  function consume(expected: string): void {
    if (peek() !== expected) {
      throw new ParseError(`Expected '${expected}'`);
    }
    pos++;
  }

  function parseValue(): JsonValue {
    skipWhitespace();
    const ch = peek();
    if (ch === undefined) {
      throw new ParseError('Unexpected end of input');
    }
    switch (ch) {
      case '{':
        return parseObject();
      case '[':
        return parseArray();
      case '"':
        return parseString();
      case 't':
        return parseLiteral('true', { type: 'boolean', value: true });
      case 'f':
        return parseLiteral('false', { type: 'boolean', value: false });
      case 'n':
        return parseLiteral('null', { type: 'null', value: null });
      default:
        if (ch === '-' || (ch >= '0' && ch <= '9')) {
          return parseNumber();
        }
        throw new ParseError(`Unexpected character '${ch}'`);
    }
  }

  function parseLiteral(lit: string, result: JsonValue): JsonValue {
    for (let i = 0; i < lit.length; i++) {
      if (pos + i >= input.length || input[pos + i] !== lit[i]) {
        throw new ParseError(`Invalid literal`);
      }
    }
    pos += lit.length;
    return result;
  }

  function parseNumber(): JsonValue {
    const start = pos;
    // Optional minus
    if (peek() === '-') {
      pos++;
    }
    // Integer part
    if (peek() === '0') {
      pos++;
      // After leading zero, must not have another digit
      const next = peek();
      if (next !== undefined && next >= '0' && next <= '9') {
        throw new ParseError('Leading zeros not allowed');
      }
    } else if (peek() !== undefined && peek()! >= '1' && peek()! <= '9') {
      while (peek() !== undefined && peek()! >= '0' && peek()! <= '9') {
        pos++;
      }
    } else {
      throw new ParseError('Invalid number');
    }
    // Fraction
    if (peek() === '.') {
      pos++;
      if (peek() === undefined || !(peek()! >= '0' && peek()! <= '9')) {
        throw new ParseError('Invalid fraction');
      }
      while (peek() !== undefined && peek()! >= '0' && peek()! <= '9') {
        pos++;
      }
    }
    // Exponent
    if (peek() === 'e' || peek() === 'E') {
      pos++;
      if (peek() === '+' || peek() === '-') {
        pos++;
      }
      if (peek() === undefined || !(peek()! >= '0' && peek()! <= '9')) {
        throw new ParseError('Invalid exponent');
      }
      while (peek() !== undefined && peek()! >= '0' && peek()! <= '9') {
        pos++;
      }
    }
    const rawText = input.slice(start, pos);
    return { type: 'number', rawNumberText: rawText };
  }

  function parseString(): JsonValue {
    consume('"');
    let decoded = '';
    while (pos < input.length) {
      const ch = input[pos];
      if (ch === '"') {
        pos++;
        return { type: 'string', value: decoded };
      }
      if (ch === '\\') {
        pos++;
        if (pos >= input.length) {
          throw new ParseError('Unexpected end of escape');
        }
        const esc = input[pos];
        pos++;
        switch (esc) {
          case '"':
            decoded += '"';
            break;
          case '\\':
            decoded += '\\';
            break;
          case '/':
            decoded += '/';
            break;
          case 'b':
            decoded += '\b';
            break;
          case 'f':
            decoded += '\f';
            break;
          case 'n':
            decoded += '\n';
            break;
          case 'r':
            decoded += '\r';
            break;
          case 't':
            decoded += '\t';
            break;
          case 'u': {
            if (pos + 4 > input.length) {
              throw new ParseError('Incomplete unicode escape');
            }
            const hexStr = input.slice(pos, pos + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hexStr)) {
              throw new ParseError('Invalid unicode escape');
            }
            pos += 4;
            const code = parseInt(hexStr, 16);
            decoded += String.fromCharCode(code);
            break;
          }
          default:
            throw new ParseError(`Unknown escape sequence \\${esc}`);
        }
      } else {
        // Check for control characters (below U+0020) which are invalid inside strings
        if (ch.charCodeAt(0) < 0x20) {
          throw new ParseError('Control character in string');
        }
        decoded += ch;
        pos++;
      }
    }
    throw new ParseError('Unterminated string');
  }

  function parseObject(): JsonValue {
    consume('{');
    skipWhitespace();
    const members: Array<[string, JsonValue]> = [];
    if (peek() === '}') {
      pos++;
      return { type: 'object', value: members };
    }
    while (true) {
      skipWhitespace();
      if (peek() !== '"') {
        throw new ParseError('Expected key');
      }
      const keyVal = parseString();
      const key = keyVal.value as string;
      skipWhitespace();
      consume(':');
      skipWhitespace();
      const val = parseValue();
      members.push([key, val]);
      skipWhitespace();
      const next = peek();
      if (next === ',') {
        pos++;
        continue;
      } else if (next === '}') {
        pos++;
        break;
      } else {
        throw new ParseError('Expected , or }');
      }
    }
    return { type: 'object', value: members };
  }

  function parseArray(): JsonValue {
    consume('[');
    skipWhitespace();
    const elements: JsonValue[] = [];
    if (peek() === ']') {
      pos++;
      return { type: 'array', value: elements };
    }
    while (true) {
      skipWhitespace();
      const val = parseValue();
      elements.push(val);
      skipWhitespace();
      const next = peek();
      if (next === ',') {
        pos++;
        continue;
      } else if (next === ']') {
        pos++;
        break;
      } else {
        throw new ParseError('Expected , or ]');
      }
    }
    return { type: 'array', value: elements };
  }

  skipWhitespace();
  if (pos >= input.length) {
    throw new ParseError('Empty input');
  }
  const result = parseValue();
  skipWhitespace();
  if (pos < input.length) {
    throw new ParseError('Trailing garbage');
  }
  return result;
}

// --- Canonical output formatting ---

function formatValue(value: JsonValue, indentLevel: number): string {
  const indent = '  '.repeat(indentLevel);
  const childIndent = '  '.repeat(indentLevel + 1);

  switch (value.type) {
    case 'null':
      return 'null';
    case 'boolean':
      return value.value ? 'true' : 'false';
    case 'number':
      return value.rawNumberText!;
    case 'string':
      return encodeString(value.value as string);
    case 'array': {
      const arr = value.value as JsonValue[];
      if (arr.length === 0) {
        return '[]';
      }
      const lines: string[] = ['['];
      for (let i = 0; i < arr.length; i++) {
        const elem = arr[i];
        const formatted = formatValue(elem, indentLevel + 1);
        const comma = i < arr.length - 1 ? ',' : '';
        lines.push(childIndent + formatted + comma);
      }
      lines.push(indent + ']');
      return lines.join('\n');
    }
    case 'object': {
      const members = value.value as Array<[string, JsonValue]>;
      // Build a map where last occurrence wins
      const map = new Map<string, JsonValue>();
      for (const [k, v] of members) {
        map.set(k, v);
      }
      // Sort keys by UTF-16 code units (default JS sort)
      const sortedKeys = Array.from(map.keys()).sort((a, b) => {
        // Default lexicographic comparison on strings uses UTF-16 code units
        if (a < b) return -1;
        if (a > b) return 1;
        return 0;
      });
      if (sortedKeys.length === 0) {
        return '{}';
      }
      const lines: string[] = ['{'];
      for (let i = 0; i < sortedKeys.length; i++) {
        const k = sortedKeys[i];
        const v = map.get(k)!;
        const encodedKey = encodeString(k);
        const formattedVal = formatValue(v, indentLevel + 1);
        const comma = i < sortedKeys.length - 1 ? ',' : '';
        lines.push(childIndent + encodedKey + ': ' + formattedVal + comma);
      }
      lines.push(indent + '}');
      return lines.join('\n');
    }
    default:
      throw new Error('Unknown type');
  }
}

function encodeString(s: string): string {
  let result = '"';
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    const code = s.charCodeAt(i);
    switch (code) {
      case 0x22: // "
        result += '\\"';
        break;
      case 0x5C: // \
        result += '\\\\';
        break;
      case 0x0A: // newline
        result += '\\n';
        break;
      case 0x09: // tab
        result += '\\t';
        break;
      case 0x0D: // CR
        result += '\\r';
        break;
      default:
        if (code < 0x20) {
          // Control character below space: encode as \uXXXX with lowercase hex
          result += '\\u' + code.toString(16).padStart(4, '0').toLowerCase();
        } else if (code >= 0xD800 && code <= 0xDBFF) {
          // High surrogate: check if followed by low surrogate
          if (i + 1 < s.length) {
            const nextCode = s.charCodeAt(i + 1);
            if (nextCode >= 0xDC00 && nextCode <= 0xDFFF) {
              // Valid surrogate pair: output both characters as-is
              result += ch + s[i + 1];
              i++; // skip next char
            } else {
              // Unpaired high surrogate
              result += '\\u' + code.toString(16).padStart(4, '0').toLowerCase();
            }
          } else {
            // Unpaired high surrogate at end
            result += '\\u' + code.toString(16).padStart(4, '0').toLowerCase();
          }
        } else if (code >= 0xDC00 && code <= 0xDFFF) {
          // Lone low surrogate (not preceded by valid high surrogate)
          result += '\\u' + code.toString(16).padStart(4, '0').toLowerCase();
        } else {
          // All other characters printed as themselves
          result += ch;
        }
    }
  }
  result += '"';
  return result;
}

// --- Main ---

try {
  const parsed = parseJson(input);
  const output = formatValue(parsed, 0);
  console.log(output);
} catch (e) {
  console.log('ERR');
}

process.exit(0);

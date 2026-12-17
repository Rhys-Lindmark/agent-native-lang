import * as fs from 'node:fs';

/**
 * The task requires a custom JSON parser because JSON.parse() does not 
 * preserve the exact text of numbers and doesn't strictly forbid 
 * trailing commas or certain invalid formats in the way required.
 */

type JsonValue = 
  | { type: 'number', value: string }
  | { type: 'string', value: string }
  | { type: 'boolean', value: boolean }
  | { type: 'null' }
  | { type: 'array', value: JsonValue[] }
  | { type: 'object', value: Record<string, JsonValue> };

class JsonParser {
  private pos = 0;
  private input: string;

  constructor(input: string) {
    this.input = input;
  }

  private peek() { return this.input[this.pos]; }
  private eat() { return this.input[this.pos++]; }

  private whitespace() {
    while (this.pos < this.input.length && /[\s]/.test(this.peek())) {
      this.pos++;
    }
  }

  parse(): JsonValue {
    this.whitespace();
    if (this.pos >= this.input.length) throw new Error('ERR');
    const res = this.value();
    this.whitespace();
    if (this.pos < this.input.length) throw new Error('ERR');
    return res;
  }

  private value(): JsonValue {
    const char = this.peek();
    if (char === '{') return this.object();
    if (char === '[') return this.array();
    if (char === '"') return this.string();
    if (char === 't' || char === 'f' || char === 'n') return this.literal();
    if (char === '-' || (char >= '0' && char <= '9')) return this.number();
    throw new Error('ERR');
  }

  private literal(): JsonValue {
    if (this.input.startsWith('true', this.pos)) {
      this.pos += 4;
      return { type: 'boolean', value: true };
    }
    if (this.input.startsWith('false', this.pos)) {
      this.pos += 5;
      return { type: 'boolean', value: false };
    }
    if (this.input.startsWith('null', this.pos)) {
      this.pos += 4;
      return { type: 'null' };
    }
    throw new Error('ERR');
  }

  private number(): JsonValue {
    const start = this.pos;
    const pattern = /^-?(0|[1-9][0-9]*)((\.[0-9]+)?([eE][+-]?[0-9]+)?)$/;
    
    // Manual scan to find the end of the number token
    let current = this.pos;
    while (current < this.input.length) {
      const c = this.input[current];
      if (!/-0123456789.eE+/i.test(c)) break;
      current++;
    }
    
    const raw = this.input.slice(start, current);
    if (!pattern.test(raw)) throw new Error('ERR');
    this.pos = current;
    return { type: 'number', value: raw };
  }

  private string(): JsonValue {
    this.eat(); // "
    let result = "";
    while (this.pos < this.input.length) {
      const char = this.eat();
      if (char === '"') return { type: 'string', value: result };
      if (char === '\\') {
        const esc = this.eat();
        if (esc === '"') result += '"';
        else if (esc === '\\') result += '\\';
        else if (esc === '/') result += '/';
        else if (esc === 'b') result += '\b';
        else if (esc === 'f') result += '\f';
        else if (esc === 'n') result += '\n';
        else if (esc === 'r') result += '\r';
        else if (esc === 't') result += '\t';
        else if (esc === 'u') {
          let hex = "";
          for (let i = 0; i < 4; i++) {
            const h = this.eat();
            if (!/^[0-9a-fA-F]$/.test(h)) throw new Error('ERR');
            hex += h;
          }
          result += String.fromCharCode(parseInt(hex, 16));
        } else throw new Error('ERR');
      } else {
        if (char.charCodeAt(0) < 0x20) throw new Error('ERR');
        result += char;
      }
    }
    throw new Error('ERR');
  }

  private array(): JsonValue {
    this.eat(); // [
    const arr: JsonValue[] = [];
    this.whitespace();
    if (this.peek() === ']') {
      this.eat();
      return { type: 'array', value: arr };
    }
    while (true) {
      arr.push(this.value());
      this.whitespace();
      const next = this.eat();
      if (next === ']') break;
      if (next !== ',') throw new Error('ERR');
      this.whitespace();
      if (this.peek() === ']') throw new Error('ERR'); // Trailing comma
    }
    return { type: 'array', value: arr };
  }

  private object(): JsonValue {
    this.eat(); // {
    const obj: Record<string, JsonValue> = {};
    this.whitespace();
    if (this.peek() === '}') {
      this.eat();
      return { type: 'object', value: obj };
    }
    while (true) {
      this.whitespace();
      if (this.peek() !== '"') throw new Error('ERR');
      const keyObj = this.string();
      const key = keyObj.value;
      this.whitespace();
      if (this.eat() !== ':') throw new Error('ERR');
      this.whitespace();
      obj[key] = this.value();
      this.whitespace();
      const next = this.eat();
      if (next === '}') break;
      if (next !== ',') throw new Error('ERR');
      this.whitespace();
      if (this.peek() === '}') throw new Error('ERR'); // Trailing comma
    }
    return { type: 'object', value: obj };
  }
}

function formatString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    const code = s.charCodeAt(i);
    if (c === '"') out += '\\"';
    else if (c === '\\') out += '\\\\';
    else if (c === '\n') out += '\\n';
    else if (c === '\r') out += '\\r';
    else if (c === '\t') out += '\\t';
    else if (code < 0x20 || (code >= 0xD800 && code <= 0xDFFF)) {
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else {
      out += c;
    }
  }
  return out + '"';
}

function stringify(val: JsonValue, indent: number): string {
  const space = ' '.repeat(indent * 2);
  if (val.type === 'number') return val.value;
  if (val.type === 'boolean') return val.value.toString();
  if (val.type === 'null') return 'null';
  if (val.type === 'string') return formatString(val.value);
  if (val.type === 'array') {
    if (val.value.length === 0) return '[]';
    let res = '[\n';
    for (let i = 0; i < val.value.length; i++) {
      res += `${space}  ${stringify(val.value[i], indent + 1)}${i < val.value.length - 1 ? ',' : ''}\n`;
    }
    res += `${space}]`;
    return res;
  }
  if (val.type === 'object') {
    const keys = Object.keys(val.value).sort();
    if (keys.length === 0) return '{}';
    let res = '{\n';
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      res += `${space}  ${formatString(k)}: ${stringify(val.value[k], indent + 1)}${i < keys.length - 1 ? ',' : ''}\n`;
    }
    res += `${space}}`;
    return res;
  }
  return '';
}

function main() {
  try {
    let input = '';
    const buffer = fs.readFileSync(0, 'utf8');
    input = buffer;
    const parser = new JsonParser(input);
    const result = parser.parse();
    process.stdout.write(stringify(result, 0) + '\n');
  } catch (e) {
    process.stdout.write('ERR\n');
  }
}

main();

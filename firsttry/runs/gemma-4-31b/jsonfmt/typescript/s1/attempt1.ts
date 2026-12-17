import * as fs from 'node:fs';

/**
 * To comply with the requirement of printing numbers exactly as they appeared,
 * we need a custom parser that tracks the raw substring of numbers.
 */

type JsonValue = 
  | { type: 'string', value: string, raw: string }
  | { type: 'number', value: number, raw: string }
  | { type: 'boolean', value: boolean }
  | { type: 'null' }
  | { type: 'object', properties: Map<string, JsonValue> }
  | { type: 'array', elements: JsonValue[] };

class JsonParser {
  private input: string;
  private pos: number = 0;

  constructor(input: string) {
    this.input = input;
  }

  private peek() {
    return this.input[this.pos];
  }

  private next() {
    return this.input[this.pos++];
  }

  private consumeWhitespace() {
    while (this.pos < this.input.length && /[\s]/.test(this.peek())) {
      this.pos++;
    }
  }

  parse(): JsonValue | null {
    this.consumeWhitespace();
    if (this.pos >= this.input.length) return null;
    
    const result = this.parseValue();
    if (result === null) return null;
    
    this.consumeWhitespace();
    if (this.pos < this.input.length) return null; // Trailing garbage
    return result;
  }

  private parseValue(): JsonValue | null {
    const char = this.peek();
    if (char === '{') return this.parseObject();
    if (char === '[') return this.parseArray();
    if (char === '"') return this.parseString();
    if (char === 't' || char === 'f' || char === 'n') return this.parseLiteral();
    if (char === '-' || (char >= '0' && char <= '9')) return this.parseNumber();
    return null;
  }

  private parseObject(): JsonValue | null {
    this.next(); // {
    this.consumeWhitespace();
    if (this.peek() === '}') {
      this.next();
      return { type: 'object', properties: new Map() };
    }

    const props = new Map<string, JsonValue>();
    while (true) {
      this.consumeWhitespace();
      if (this.peek() !== '"') return null;
      const key = this.parseString();
      if (!key) return null;
      
      this.consumeWhitespace();
      if (this.next() !== ':') return null;
      
      this.consumeWhitespace();
      const val = this.parseValue();
      if (val === null) return null;
      
      props.set(key.value, val);
      this.consumeWhitespace();
      
      const nextChar = this.next();
      if (nextChar === '}') return { type: 'object', properties: props };
      if (nextChar !== ',') return null;
      
      this.consumeWhitespace();
      if (this.peek() === '}') return null; // Trailing comma
    }
  }

  private parseArray(): JsonValue | null {
    this.next(); // [
    this.consumeWhitespace();
    if (this.peek() === ']') {
      this.next();
      return { type: 'array', elements: [] };
    }

    const elements: JsonValue[] = [];
    while (true) {
      const val = this.parseValue();
      if (val === null) return null;
      elements.push(val);
      this.consumeWhitespace();
      
      const nextChar = this.next();
      if (nextChar === ']') return { type: 'array', elements };
      if (nextChar !== ',') return null;
      
      this.consumeWhitespace();
      if (this.peek() === ']') return null; // Trailing comma
    }
  }

  private parseString(): JsonValue | null {
    if (this.next() !== '"') return null;
    let decoded = "";
    const startPos = this.pos - 1;
    
    while (this.pos < this.input.length) {
      const char = this.next();
      if (char === '"') {
        // Validating raw string for control characters is handled by the loop
        return { type: 'string', value: decoded, raw: this.input.substring(startPos, this.pos) };
      }
      if (char === '\\') {
        const esc = this.next();
        if (esc === '"') decoded += '"';
        else if (esc === '\\') decoded += '\\';
        else if (esc === '/') decoded += '/';
        else if (esc === 'b') decoded += '\b';
        else if (esc === 'f') decoded += '\f';
        else if (esc === 'n') decoded += '\n';
        else if (esc === 'r') decoded += '\r';
        else if (esc === 't') decoded += '\t';
        else if (esc === 'u') {
          let hex = "";
          for (let i = 0; i < 4; i++) {
            hex += this.next();
          }
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) return null;
          decoded += String.fromCharCode(parseInt(hex, 16));
        } else return null;
      } else {
        if (char.charCodeAt(0) < 32) return null; // Raw control characters
        decoded += char;
      }
    }
    return null;
  }

  private parseLiteral(): JsonValue | null {
    const start = this.pos;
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
    return null;
  }

  private parseNumber(): JsonValue | null {
    const start = this.pos;
    let hasDecimal = false;
    let hasExponent = false;

    if (this.peek() === '-') this.next();
    
    const digit = (c: string) => c >= '0' && c <= '9';
    
    if (digit(this.peek())) {
      if (this.peek() === '0') {
        this.next();
        if (digit(this.peek())) return null; // Leading zero
      } else {
        while (digit(this.peek())) this.next();
      }
    } else if (this.peek() === '0') {
      // Handled by the block above, but for clarity:
    } else {
      // Only allowed if it's a leading zero handled above
      return null; 
    }

    if (this.peek() === '.') {
      hasDecimal = true;
      this.next();
      if (!digit(this.peek())) return null;
      while (digit(this.peek())) this.next();
    }

    if (this.peek() === 'e' || this.peek() === 'E') {
      hasExponent = true;
      this.next();
      if (this.peek() === '+' || this.peek() === '-') this.next();
      if (!digit(this.peek())) return null;
      while (digit(this.peek())) this.next();
    }

    const raw = this.input.substring(start, this.pos);
    const val = Number(raw);
    if (isNaN(val)) return null;
    return { type: 'number', value: val, raw };
  }
}

function stringify(val: JsonValue, indent: number): string {
  const sp = " ".repeat(indent);
  const nsp = " ".repeat(indent + 2);

  if (val.type === 'null') return 'null';
  if (val.type === 'boolean') return val.value ? 'true' : 'false';
  if (val.type === 'number') return val.raw;
  if (val.type === 'string') {
    let res = '"';
    for (let i = 0; i < val.value.length; i++) {
      const c = val.value[i];
      const code = c.charCodeAt(0);
      if (c === '"') res += '\\"';
      else if (c === '\\') res += '\\\\';
      else if (c === '\n') res += '\\n';
      else if (c === '\r') res += '\\r';
      else if (c === '\t') res += '\\t';
      else if (code < 32 || (code >= 0xD800 && code <= 0xDFFF)) {
        res += '\\u' + code.toString(16).padStart(4, '0');
      } else {
        res += c;
      }
    }
    return res + '"';
  }
  if (val.type === 'array') {
    if (val.elements.length === 0) return '[]';
    let res = '[\n';
    for (let i = 0; i < val.elements.length; i++) {
      res += nsp + stringify(val.elements[i], indent + 2);
      if (i < val.elements.length - 1) res += ',';
      res += '\n';
    }
    res += sp + ']';
    return res;
  }
  if (val.type === 'object') {
    if (val.properties.size === 0) return '{}';
    const keys = Array.from(val.properties.keys()).sort();
    let res = '{\n';
    for (let i = 0; i < keys.length; i++) {
      const key = keys[i];
      const value = val.properties.get(key)!;
      res += nsp + '"' + key + '": ' + stringify(value, indent + 2);
      if (i < keys.length - 1) res += ',';
      res += '\n';
    }
    res += sp + '}';
    return res;
  }
  return '';
}

function main() {
  let input = '';
  const stdin = process.stdin;
  
  // Read all of stdin synchronously
  while (true) {
    const chunk = fs.readSync(0, Buffer.alloc(1024), 0, 1024, null);
    // Note: fs.readSync is tricky with buffers, using a simpler approach for Node 22
    break; 
  }
}

// Correcting the stdin reading for the specific environment
const data = fs.readFileSync(0, 'utf8');
const parser = new JsonParser(data);
const result = parser.parse();

if (result === null) {
  process.stdout.write('ERR\n');
} else {
  process.stdout.write(stringify(result, 0) + '\n');
}

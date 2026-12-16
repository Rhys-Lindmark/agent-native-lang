// Canonical JSON printer for Deno 2 (strict mode, no npm packages)

type JSONValue =
  | { type: "null" }
  | { type: "bool"; value: boolean }
  | { type: "number"; raw: string }
  | { type: "string"; value: string }
  | { type: "array"; items: JSONValue[] }
  | { type: "object"; entries: Map<string, JSONValue> };

class ParseError extends Error {}

class Parser {
  private s: string;
  private i: number = 0;
  constructor(s: string) {
    this.s = s;
  }

  parse(): JSONValue {
    this.skipWs();
    const v = this.parseValue();
    this.skipWs();
    if (this.i !== this.s.length) throw new ParseError("trailing");
    return v;
  }

  private skipWs(): void {
    while (this.i < this.s.length) {
      const c = this.s.charCodeAt(this.i);
      if (c === 0x20 || c === 0x09 || c === 0x0a || c === 0x0d) {
        this.i++;
      } else break;
    }
  }

  private parseValue(): JSONValue {
    if (this.i >= this.s.length) throw new ParseError("eof");
    const c = this.s[this.i];
    if (c === '"') return { type: "string", value: this.parseString() };
    if (c === '{') return this.parseObject();
    if (c === '[') return this.parseArray();
    if (c === 't') {
      this.expect("true");
      return { type: "bool", value: true };
    }
    if (c === 'f') {
      this.expect("false");
      return { type: "bool", value: false };
    }
    if (c === 'n') {
      this.expect("null");
      return { type: "null" };
    }
    if (c === '-' || (c >= '0' && c <= '9')) {
      return { type: "number", raw: this.parseNumber() };
    }
    throw new ParseError("unexpected");
  }

  private expect(word: string): void {
    if (this.s.startsWith(word, this.i)) {
      this.i += word.length;
    } else {
      throw new ParseError("expected " + word);
    }
  }

  private parseNumber(): string {
    const start = this.i;
    if (this.s[this.i] === '-') this.i++;
    // int part
    if (this.i >= this.s.length) throw new ParseError("num");
    const c = this.s[this.i];
    if (c === '0') {
      this.i++;
    } else if (c >= '1' && c <= '9') {
      this.i++;
      while (this.i < this.s.length) {
        const d = this.s[this.i];
        if (d >= '0' && d <= '9') this.i++;
        else break;
      }
    } else {
      throw new ParseError("num");
    }
    // fraction
    if (this.i < this.s.length && this.s[this.i] === '.') {
      this.i++;
      const fs = this.i;
      while (this.i < this.s.length) {
        const d = this.s[this.i];
        if (d >= '0' && d <= '9') this.i++;
        else break;
      }
      if (this.i === fs) throw new ParseError("frac");
    }
    // exponent
    if (this.i < this.s.length && (this.s[this.i] === 'e' || this.s[this.i] === 'E')) {
      this.i++;
      if (this.i < this.s.length && (this.s[this.i] === '+' || this.s[this.i] === '-')) this.i++;
      const es = this.i;
      while (this.i < this.s.length) {
        const d = this.s[this.i];
        if (d >= '0' && d <= '9') this.i++;
        else break;
      }
      if (this.i === es) throw new ParseError("exp");
    }
    return this.s.slice(start, this.i);
  }

  private parseString(): string {
    // assumes current char is '"'
    this.i++; // skip opening quote
    let out = "";
    while (true) {
      if (this.i >= this.s.length) throw new ParseError("unterminated");
      const code = this.s.charCodeAt(this.i);
      if (code === 0x22) {
        this.i++;
        return out;
      }
      if (code < 0x20) throw new ParseError("ctrl");
      if (code === 0x5c) {
        this.i++;
        if (this.i >= this.s.length) throw new ParseError("esc");
        const e = this.s[this.i];
        this.i++;
        switch (e) {
          case '"': out += '"'; break;
          case '\\': out += '\\'; break;
          case '/': out += '/'; break;
          case 'b': out += '\b'; break;
          case 'f': out += '\f'; break;
          case 'n': out += '\n'; break;
          case 'r': out += '\r'; break;
          case 't': out += '\t'; break;
          case 'u': {
            if (this.i + 4 > this.s.length) throw new ParseError("u");
            let hex = this.s.slice(this.i, this.i + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("uhex");
            this.i += 4;
            out += String.fromCharCode(parseInt(hex, 16));
            break;
          }
          default:
            throw new ParseError("badesc");
        }
      } else {
        out += this.s[this.i];
        this.i++;
      }
    }
  }

  private parseObject(): JSONValue {
    this.i++; // '{'
    const entries = new Map<string, JSONValue>();
    this.skipWs();
    if (this.i < this.s.length && this.s[this.i] === '}') {
      this.i++;
      return { type: "object", entries };
    }
    while (true) {
      this.skipWs();
      if (this.i >= this.s.length || this.s[this.i] !== '"') throw new ParseError("key");
      const key = this.parseString();
      this.skipWs();
      if (this.i >= this.s.length || this.s[this.i] !== ':') throw new ParseError("colon");
      this.i++;
      this.skipWs();
      const val = this.parseValue();
      entries.set(key, val);
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof obj");
      const c = this.s[this.i];
      if (c === ',') {
        this.i++;
        this.skipWs();
        // trailing comma check: next must be '"'
        if (this.i >= this.s.length || this.s[this.i] !== '"') throw new ParseError("trailing comma");
        continue;
      } else if (c === '}') {
        this.i++;
        return { type: "object", entries };
      } else {
        throw new ParseError("obj sep");
      }
    }
  }

  private parseArray(): JSONValue {
    this.i++; // '['
    const items: JSONValue[] = [];
    this.skipWs();
    if (this.i < this.s.length && this.s[this.i] === ']') {
      this.i++;
      return { type: "array", items };
    }
    while (true) {
      this.skipWs();
      items.push(this.parseValue());
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof arr");
      const c = this.s[this.i];
      if (c === ',') {
        this.i++;
        this.skipWs();
        // trailing comma check: next must start a value
        if (this.i >= this.s.length) throw new ParseError("trailing comma");
        const nc = this.s[this.i];
        if (nc === ']') throw new ParseError("trailing comma");
        continue;
      } else if (c === ']') {
        this.i++;
        return { type: "array", items };
      } else {
        throw new ParseError("arr sep");
      }
    }
  }
}

function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const code = s.charCodeAt(i);
    if (code === 0x22) {
      out += '\\"';
    } else if (code === 0x5c) {
      out += '\\\\';
    } else if (code === 0x0a) {
      out += '\\n';
    } else if (code === 0x09) {
      out += '\\t';
    } else if (code === 0x0d) {
      out += '\\r';
    } else if (code < 0x20) {
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate; check for valid low surrogate
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += s[i];
          out += s[i + 1];
          i++;
          continue;
        }
      }
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      // unpaired low surrogate
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else {
      out += s[i];
    }
  }
  out += '"';
  return out;
}

function print(v: JSONValue, indent: number, out: string[]): void {
  const pad = '  '.repeat(indent);
  const padInner = '  '.repeat(indent + 1);
  switch (v.type) {
    case "null":
      out.push("null");
      break;
    case "bool":
      out.push(v.value ? "true" : "false");
      break;
    case "number":
      out.push(v.raw);
      break;
    case "string":
      out.push(encodeString(v.value));
      break;
    case "array": {
      if (v.items.length === 0) {
        out.push("[]");
      } else {
        out.push("[\n");
        for (let i = 0; i < v.items.length; i++) {
          out.push(padInner);
          print(v.items[i], indent + 1, out);
          if (i < v.items.length - 1) out.push(",");
          out.push("\n");
        }
        out.push(pad + "]");
      }
      break;
    }
    case "object": {
      if (v.entries.size === 0) {
        out.push("{}");
      } else {
        const keys = Array.from(v.entries.keys()).sort();
        out.push("{\n");
        for (let i = 0; i < keys.length; i++) {
          const k = keys[i];
          out.push(padInner + encodeString(k) + ": ");
          print(v.entries.get(k)!, indent + 1, out);
          if (i < keys.length - 1) out.push(",");
          out.push("\n");
        }
        out.push(pad + "}");
      }
      break;
    }
  }
}

async function main(): Promise<void> {
  const input = await new Response(Deno.stdin.readable).text();
  let result: JSONValue;
  try {
    const p = new Parser(input);
    result = p.parse();
  } catch (_e) {
    await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
    return;
  }
  const out: string[] = [];
  print(result, 0, out);
  out.push("\n");
  await Deno.stdout.write(new TextEncoder().encode(out.join("")));
}

await main();

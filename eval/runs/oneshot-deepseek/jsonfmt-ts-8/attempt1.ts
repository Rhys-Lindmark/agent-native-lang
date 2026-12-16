// Canonical JSON formatter for Deno 2

type JsonValue =
  | { type: "null" }
  | { type: "bool"; value: boolean }
  | { type: "number"; text: string }
  | { type: "string"; value: string }
  | { type: "array"; items: JsonValue[] }
  | { type: "object"; entries: Map<string, JsonValue> };

class ParseError extends Error {}

class Parser {
  private s: string;
  private i: number;
  constructor(s: string) {
    this.s = s;
    this.i = 0;
  }

  private peek(): string {
    return this.i < this.s.length ? this.s[this.i] : "";
  }

  private skipWs(): void {
    while (this.i < this.s.length) {
      const c = this.s.charCodeAt(this.i);
      if (c === 0x20 || c === 0x09 || c === 0x0a || c === 0x0d) {
        this.i++;
      } else {
        break;
      }
    }
  }

  parseDocument(): JsonValue {
    this.skipWs();
    const v = this.parseValue();
    this.skipWs();
    if (this.i !== this.s.length) throw new ParseError("trailing");
    return v;
  }

  private parseValue(): JsonValue {
    const c = this.peek();
    if (c === "") throw new ParseError("eof");
    if (c === "{") return this.parseObject();
    if (c === "[") return this.parseArray();
    if (c === '"') return { type: "string", value: this.parseString() };
    if (c === "t") {
      this.expect("true");
      return { type: "bool", value: true };
    }
    if (c === "f") {
      this.expect("false");
      return { type: "bool", value: false };
    }
    if (c === "n") {
      this.expect("null");
      return { type: "null" };
    }
    if (c === "-" || (c >= "0" && c <= "9")) {
      return { type: "number", text: this.parseNumber() };
    }
    throw new ParseError("unexpected");
  }

  private expect(word: string): void {
    if (this.s.substr(this.i, word.length) !== word) throw new ParseError("expect");
    this.i += word.length;
  }

  private parseObject(): JsonValue {
    this.i++; // {
    const entries = new Map<string, JsonValue>();
    this.skipWs();
    if (this.peek() === "}") {
      this.i++;
      return { type: "object", entries };
    }
    while (true) {
      this.skipWs();
      if (this.peek() !== '"') throw new ParseError("key");
      const key = this.parseString();
      this.skipWs();
      if (this.peek() !== ":") throw new ParseError("colon");
      this.i++;
      this.skipWs();
      const val = this.parseValue();
      entries.set(key, val);
      this.skipWs();
      const c = this.peek();
      if (c === ",") {
        this.i++;
        continue;
      } else if (c === "}") {
        this.i++;
        return { type: "object", entries };
      } else {
        throw new ParseError("obj sep");
      }
    }
  }

  private parseArray(): JsonValue {
    this.i++; // [
    const items: JsonValue[] = [];
    this.skipWs();
    if (this.peek() === "]") {
      this.i++;
      return { type: "array", items };
    }
    while (true) {
      this.skipWs();
      items.push(this.parseValue());
      this.skipWs();
      const c = this.peek();
      if (c === ",") {
        this.i++;
        continue;
      } else if (c === "]") {
        this.i++;
        return { type: "array", items };
      } else {
        throw new ParseError("arr sep");
      }
    }
  }

  private parseString(): string {
    // assumes current char is '"'
    this.i++;
    let out = "";
    while (true) {
      if (this.i >= this.s.length) throw new ParseError("str eof");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x22) {
        this.i++;
        return out;
      }
      if (c === 0x5c) {
        this.i++;
        if (this.i >= this.s.length) throw new ParseError("esc eof");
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
            if (this.i + 4 > this.s.length) throw new ParseError("u esc");
            const hex = this.s.substr(this.i, 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("u hex");
            this.i += 4;
            out += String.fromCharCode(parseInt(hex, 16));
            break;
          }
          default:
            throw new ParseError("bad esc");
        }
      } else if (c < 0x20) {
        throw new ParseError("ctrl");
      } else {
        out += this.s[this.i];
        this.i++;
      }
    }
  }

  private parseNumber(): string {
    const start = this.i;
    if (this.peek() === "-") this.i++;
    // int part
    if (this.peek() === "0") {
      this.i++;
      if (this.peek() >= "0" && this.peek() <= "9") throw new ParseError("leading zero");
    } else if (this.peek() >= "1" && this.peek() <= "9") {
      while (this.peek() >= "0" && this.peek() <= "9") this.i++;
    } else {
      throw new ParseError("num");
    }
    // frac
    if (this.peek() === ".") {
      this.i++;
      if (!(this.peek() >= "0" && this.peek() <= "9")) throw new ParseError("frac");
      while (this.peek() >= "0" && this.peek() <= "9") this.i++;
    }
    // exp
    if (this.peek() === "e" || this.peek() === "E") {
      this.i++;
      if (this.peek() === "+" || this.peek() === "-") this.i++;
      if (!(this.peek() >= "0" && this.peek() <= "9")) throw new ParseError("exp");
      while (this.peek() >= "0" && this.peek() <= "9") this.i++;
    }
    return this.s.substring(start, this.i);
  }
}

function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const code = s.charCodeAt(i);
    if (code === 0x22) out += '\\"';
    else if (code === 0x5c) out += '\\\\';
    else if (code === 0x0a) out += '\\n';
    else if (code === 0x09) out += '\\t';
    else if (code === 0x0d) out += '\\r';
    else if (code < 0x20) {
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate; check for valid low
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += s[i] + s[i + 1];
          i++;
          continue;
        }
      }
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      out += '\\u' + code.toString(16).padStart(4, '0');
    } else {
      out += s[i];
    }
  }
  out += '"';
  return out;
}

function format(v: JsonValue, indent: number): string {
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (v.type) {
    case "null": return "null";
    case "bool": return v.value ? "true" : "false";
    case "number": return v.text;
    case "string": return encodeString(v.value);
    case "array": {
      if (v.items.length === 0) return "[]";
      const parts = v.items.map(it => padInner + format(it, indent + 1));
      return "[\n" + parts.join(",\n") + "\n" + pad + "]";
    }
    case "object": {
      if (v.entries.size === 0) return "{}";
      const keys = Array.from(v.entries.keys());
      keys.sort();
      const parts = keys.map(k => {
        const val = v.entries.get(k)!;
        return padInner + encodeString(k) + ": " + format(val, indent + 1);
      });
      return "{\n" + parts.join(",\n") + "\n" + pad + "}";
    }
  }
}

async function main(): Promise<void> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  let input: string;
  try {
    input = new TextDecoder("utf-8", { fatal: true }).decode(all);
  } catch {
    console.log("ERR");
    return;
  }
  let value: JsonValue;
  try {
    const p = new Parser(input);
    value = p.parseDocument();
  } catch {
    console.log("ERR");
    return;
  }
  const out = format(value, 0);
  console.log(out);
}

await main();

import * as fs from "fs";

type JsonValue =
  | { kind: "object"; members: Map<string, JsonValue> }
  | { kind: "array"; items: JsonValue[] }
  | { kind: "number"; text: string }
  | { kind: "string"; value: string }
  | { kind: "true" }
  | { kind: "false" }
  | { kind: "null" };

class ParseError extends Error {}

class Parser {
  private s: string;
  private i: number;
  constructor(s: string) {
    this.s = s;
    this.i = 0;
  }

  parse(): JsonValue {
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

  private parseValue(): JsonValue {
    if (this.i >= this.s.length) throw new ParseError("eof");
    const c = this.s.charCodeAt(this.i);
    if (c === 0x7b) return this.parseObject();
    if (c === 0x5b) return this.parseArray();
    if (c === 0x22) return { kind: "string", value: this.parseString() };
    if (c === 0x74) return this.parseLiteral("true", { kind: "true" });
    if (c === 0x66) return this.parseLiteral("false", { kind: "false" });
    if (c === 0x6e) return this.parseLiteral("null", { kind: "null" });
    if (c === 0x2d || (c >= 0x30 && c <= 0x39)) return this.parseNumber();
    throw new ParseError("value");
  }

  private parseLiteral(lit: string, v: JsonValue): JsonValue {
    if (this.s.startsWith(lit, this.i)) {
      this.i += lit.length;
      return v;
    }
    throw new ParseError("literal");
  }

  private parseObject(): JsonValue {
    this.i++; // {
    const members = new Map<string, JsonValue>();
    this.skipWs();
    if (this.i < this.s.length && this.s.charCodeAt(this.i) === 0x7d) {
      this.i++;
      return { kind: "object", members };
    }
    for (;;) {
      this.skipWs();
      if (this.i >= this.s.length || this.s.charCodeAt(this.i) !== 0x22) {
        throw new ParseError("key");
      }
      const key = this.parseString();
      this.skipWs();
      if (this.i >= this.s.length || this.s.charCodeAt(this.i) !== 0x3a) {
        throw new ParseError("colon");
      }
      this.i++;
      this.skipWs();
      const val = this.parseValue();
      members.delete(key);
      members.set(key, val);
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x2c) {
        this.i++;
        continue;
      }
      if (c === 0x7d) {
        this.i++;
        return { kind: "object", members };
      }
      throw new ParseError("obj");
    }
  }

  private parseArray(): JsonValue {
    this.i++; // [
    const items: JsonValue[] = [];
    this.skipWs();
    if (this.i < this.s.length && this.s.charCodeAt(this.i) === 0x5d) {
      this.i++;
      return { kind: "array", items };
    }
    for (;;) {
      this.skipWs();
      const val = this.parseValue();
      items.push(val);
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x2c) {
        this.i++;
        continue;
      }
      if (c === 0x5d) {
        this.i++;
        return { kind: "array", items };
      }
      throw new ParseError("arr");
    }
  }

  private parseString(): string {
    // assumes current char is '"'
    this.i++;
    let out = "";
    for (;;) {
      if (this.i >= this.s.length) throw new ParseError("str eof");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x22) {
        this.i++;
        return out;
      }
      if (c === 0x5c) {
        this.i++;
        if (this.i >= this.s.length) throw new ParseError("esc eof");
        const e = this.s.charCodeAt(this.i);
        this.i++;
        switch (e) {
          case 0x22: out += '"'; break;
          case 0x5c: out += "\\"; break;
          case 0x2f: out += "/"; break;
          case 0x62: out += "\b"; break;
          case 0x66: out += "\f"; break;
          case 0x6e: out += "\n"; break;
          case 0x72: out += "\r"; break;
          case 0x74: out += "\t"; break;
          case 0x75: {
            if (this.i + 4 > this.s.length) throw new ParseError("u eof");
            const hex = this.s.substring(this.i, this.i + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("u hex");
            this.i += 4;
            out += String.fromCharCode(parseInt(hex, 16));
            break;
          }
          default:
            throw new ParseError("esc");
        }
      } else if (c < 0x20) {
        throw new ParseError("ctrl");
      } else {
        out += this.s[this.i];
        this.i++;
      }
    }
  }

  private parseNumber(): JsonValue {
    const start = this.i;
    // -?
    if (this.s.charCodeAt(this.i) === 0x2d) this.i++;
    // int part
    if (this.i >= this.s.length) throw new ParseError("num");
    const c0 = this.s.charCodeAt(this.i);
    if (c0 === 0x30) {
      this.i++;
    } else if (c0 >= 0x31 && c0 <= 0x39) {
      this.i++;
      while (this.i < this.s.length) {
        const c = this.s.charCodeAt(this.i);
        if (c >= 0x30 && c <= 0x39) this.i++;
        else break;
      }
    } else {
      throw new ParseError("num int");
    }
    // frac
    if (this.i < this.s.length && this.s.charCodeAt(this.i) === 0x2e) {
      this.i++;
      if (this.i >= this.s.length) throw new ParseError("frac eof");
      const c = this.s.charCodeAt(this.i);
      if (!(c >= 0x30 && c <= 0x39)) throw new ParseError("frac");
      while (this.i < this.s.length) {
        const d = this.s.charCodeAt(this.i);
        if (d >= 0x30 && d <= 0x39) this.i++;
        else break;
      }
    }
    // exp
    if (this.i < this.s.length) {
      const c = this.s.charCodeAt(this.i);
      if (c === 0x65 || c === 0x45) {
        this.i++;
        if (this.i < this.s.length) {
          const s = this.s.charCodeAt(this.i);
          if (s === 0x2b || s === 0x2d) this.i++;
        }
        if (this.i >= this.s.length) throw new ParseError("exp eof");
        const d = this.s.charCodeAt(this.i);
        if (!(d >= 0x30 && d <= 0x39)) throw new ParseError("exp");
        while (this.i < this.s.length) {
          const e = this.s.charCodeAt(this.i);
          if (e >= 0x30 && e <= 0x39) this.i++;
          else break;
        }
      }
    }
    return { kind: "number", text: this.s.substring(start, this.i) };
  }
}

function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const code = s.charCodeAt(i);
    if (code === 0x22) out += '\\"';
    else if (code === 0x5c) out += "\\\\";
    else if (code === 0x0a) out += "\\n";
    else if (code === 0x09) out += "\\t";
    else if (code === 0x0d) out += "\\r";
    else if (code < 0x20) {
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += s[i] + s[i + 1];
          i++;
        } else {
          out += "\\u" + code.toString(16).padStart(4, "0");
        }
      } else {
        out += "\\u" + code.toString(16).padStart(4, "0");
      }
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      // lone low surrogate
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else {
      out += s[i];
    }
  }
  out += '"';
  return out;
}

function serialize(v: JsonValue, indent: number): string {
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (v.kind) {
    case "true": return "true";
    case "false": return "false";
    case "null": return "null";
    case "number": return v.text;
    case "string": return encodeString(v.value);
    case "array": {
      if (v.items.length === 0) return "[]";
      const lines: string[] = [];
      for (const item of v.items) {
        lines.push(padInner + serialize(item, indent + 1));
      }
      return "[\n" + lines.join(",\n") + "\n" + pad + "]";
    }
    case "object": {
      if (v.members.size === 0) return "{}";
      const keys = Array.from(v.members.keys()).sort();
      const lines: string[] = [];
      for (const k of keys) {
        const val = v.members.get(k)!;
        lines.push(padInner + encodeString(k) + ": " + serialize(val, indent + 1));
      }
      return "{\n" + lines.join(",\n") + "\n" + pad + "}";
    }
  }
}

function main(): void {
  let input: string;
  try {
    input = fs.readFileSync(0, "utf8");
  } catch {
    process.stdout.write("ERR\n");
    process.exit(0);
  }
  let result: string;
  try {
    const parser = new Parser(input);
    const val = parser.parse();
    result = serialize(val, 0);
  } catch (e) {
    if (e instanceof ParseError) {
      process.stdout.write("ERR\n");
    } else {
      process.stdout.write("ERR\n");
    }
    process.exit(0);
  }
  process.stdout.write(result + "\n");
  process.exit(0);
}

main();

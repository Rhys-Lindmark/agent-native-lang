// Canonical JSON formatter
// Reads one JSON document from stdin, writes canonical form to stdout, or ERR.

const WHITESPACE = new Set([" ", "\t", "\r", "\n"]);

class ParseError extends Error {}

interface JsonNumber {
  kind: "number";
  raw: string;
}
interface JsonString {
  kind: "string";
  value: string;
}
interface JsonBool {
  kind: "bool";
  value: boolean;
}
interface JsonNull {
  kind: "null";
}
interface JsonArray {
  kind: "array";
  items: JsonValue[];
}
interface JsonObject {
  kind: "object";
  members: Map<string, JsonValue>;
}

type JsonValue = JsonNumber | JsonString | JsonBool | JsonNull | JsonArray | JsonObject;

class Parser {
  private pos = 0;
  private readonly s: string;

  constructor(s: string) {
    this.s = s;
  }

  parseDocument(): JsonValue {
    this.skipWs();
    const v = this.parseValue();
    this.skipWs();
    if (this.pos !== this.s.length) {
      throw new ParseError("trailing garbage");
    }
    return v;
  }

  private skipWs(): void {
    while (this.pos < this.s.length && WHITESPACE.has(this.s[this.pos])) {
      this.pos++;
    }
  }

  private peek(): string | undefined {
    return this.pos < this.s.length ? this.s[this.pos] : undefined;
  }

  private parseValue(): JsonValue {
    const c = this.peek();
    if (c === undefined) throw new ParseError("unexpected end");
    if (c === "{") return this.parseObject();
    if (c === "[") return this.parseArray();
    if (c === '"') return this.parseString();
    if (c === "t") return this.parseLiteral("true", { kind: "bool", value: true });
    if (c === "f") return this.parseLiteral("false", { kind: "bool", value: false });
    if (c === "n") return this.parseLiteral("null", { kind: "null" });
    if (c === "-" || (c >= "0" && c <= "9")) return this.parseNumber();
    throw new ParseError("unexpected char");
  }

  private parseLiteral<T extends JsonValue>(lit: string, val: T): T {
    if (this.s.startsWith(lit, this.pos)) {
      this.pos += lit.length;
      return val;
    }
    throw new ParseError("bad literal");
  }

  private parseObject(): JsonObject {
    this.pos++; // {
    const members = new Map<string, JsonValue>();
    this.skipWs();
    if (this.peek() === "}") {
      this.pos++;
      return { kind: "object", members };
    }
    while (true) {
      this.skipWs();
      if (this.peek() !== '"') throw new ParseError("expected key");
      const key = this.parseString().value;
      this.skipWs();
      if (this.peek() !== ":") throw new ParseError("expected colon");
      this.pos++;
      this.skipWs();
      const val = this.parseValue();
      members.set(key, val);
      this.skipWs();
      const c = this.peek();
      if (c === ",") {
        this.pos++;
        this.skipWs();
        continue;
      }
      if (c === "}") {
        this.pos++;
        return { kind: "object", members };
      }
      throw new ParseError("expected , or }");
    }
  }

  private parseArray(): JsonArray {
    this.pos++; // [
    const items: JsonValue[] = [];
    this.skipWs();
    if (this.peek() === "]") {
      this.pos++;
      return { kind: "array", items };
    }
    while (true) {
      this.skipWs();
      const val = this.parseValue();
      items.push(val);
      this.skipWs();
      const c = this.peek();
      if (c === ",") {
        this.pos++;
        this.skipWs();
        continue;
      }
      if (c === "]") {
        this.pos++;
        return { kind: "array", items };
      }
      throw new ParseError("expected , or ]");
    }
  }

  private parseString(): JsonString {
    this.pos++; // opening quote
    let out = "";
    while (true) {
      if (this.pos >= this.s.length) throw new ParseError("unterminated string");
      const ch = this.s[this.pos];
      const code = ch.charCodeAt(0);
      if (ch === '"') {
        this.pos++;
        return { kind: "string", value: out };
      }
      if (ch === "\\") {
        this.pos++;
        if (this.pos >= this.s.length) throw new ParseError("unterminated escape");
        const esc = this.s[this.pos];
        this.pos++;
        switch (esc) {
          case '"': out += '"'; break;
          case "\\": out += "\\"; break;
          case "/": out += "/"; break;
          case "b": out += "\b"; break;
          case "f": out += "\f"; break;
          case "n": out += "\n"; break;
          case "r": out += "\r"; break;
          case "t": out += "\t"; break;
          case "u": {
            if (this.pos + 4 > this.s.length) throw new ParseError("bad \\u");
            const hex = this.s.slice(this.pos, this.pos + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("bad \\u hex");
            this.pos += 4;
            out += String.fromCharCode(parseInt(hex, 16));
            break;
          }
          default:
            throw new ParseError("unknown escape");
        }
        continue;
      }
      // Raw control characters not allowed
      if (code < 0x20) throw new ParseError("raw control char");
      out += ch;
      this.pos++;
    }
  }

  private parseNumber(): JsonNumber {
    const start = this.pos;
    if (this.s[this.pos] === "-") this.pos++;
    // integer part
    if (this.pos >= this.s.length) throw new ParseError("bad number");
    const first = this.s[this.pos];
    if (first === "0") {
      this.pos++;
    } else if (first >= "1" && first <= "9") {
      this.pos++;
      while (this.pos < this.s.length && this.s[this.pos] >= "0" && this.s[this.pos] <= "9") {
        this.pos++;
      }
    } else {
      throw new ParseError("bad number");
    }
    // fraction
    if (this.pos < this.s.length && this.s[this.pos] === ".") {
      this.pos++;
      if (this.pos >= this.s.length || !(this.s[this.pos] >= "0" && this.s[this.pos] <= "9")) {
        throw new ParseError("bad fraction");
      }
      while (this.pos < this.s.length && this.s[this.pos] >= "0" && this.s[this.pos] <= "9") {
        this.pos++;
      }
    }
    // exponent
    if (this.pos < this.s.length && (this.s[this.pos] === "e" || this.s[this.pos] === "E")) {
      this.pos++;
      if (this.pos < this.s.length && (this.s[this.pos] === "+" || this.s[this.pos] === "-")) {
        this.pos++;
      }
      if (this.pos >= this.s.length || !(this.s[this.pos] >= "0" && this.s[this.pos] <= "9")) {
        throw new ParseError("bad exponent");
      }
      while (this.pos < this.s.length && this.s[this.pos] >= "0" && this.s[this.pos] <= "9") {
        this.pos++;
      }
    }
    return { kind: "number", raw: this.s.slice(start, this.pos) };
  }
}

function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    const code = s.charCodeAt(i);
    if (ch === '"') {
      out += '\\"';
    } else if (ch === "\\") {
      out += "\\\\";
    } else if (ch === "\n") {
      out += "\\n";
    } else if (ch === "\t") {
      out += "\\t";
    } else if (ch === "\r") {
      out += "\\r";
    } else if (code < 0x20) {
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += ch + s[i + 1];
          i++;
          continue;
        }
      }
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      // unpaired low surrogate
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else {
      out += ch;
    }
  }
  out += '"';
  return out;
}

function format(v: JsonValue, indent: number): string {
  switch (v.kind) {
    case "null":
      return "null";
    case "bool":
      return v.value ? "true" : "false";
    case "number":
      return v.raw;
    case "string":
      return encodeString(v.value);
    case "array": {
      if (v.items.length === 0) return "[]";
      const pad = "  ".repeat(indent);
      const inner = "  ".repeat(indent + 1);
      const parts = v.items.map((item) => inner + format(item, indent + 1));
      return "[\n" + parts.join(",\n") + "\n" + pad + "]";
    }
    case "object": {
      if (v.members.size === 0) return "{}";
      const pad = "  ".repeat(indent);
      const inner = "  ".repeat(indent + 1);
      const keys = Array.from(v.members.keys()).sort();
      const parts = keys.map((k) => {
        const val = v.members.get(k)!;
        return inner + encodeString(k) + ": " + format(val, indent + 1);
      });
      return "{\n" + parts.join(",\n") + "\n" + pad + "}";
    }
  }
}

async function readAllStdin(): Promise<string> {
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
  return new TextDecoder("utf-8", { fatal: true }).decode(all);
}

async function main(): Promise<void> {
  let input: string;
  try {
    input = await readAllStdin();
  } catch {
    console.log("ERR");
    return;
  }
  try {
    const parser = new Parser(input);
    const value = parser.parseDocument();
    const out = format(value, 0) + "\n";
    await Deno.stdout.write(new TextEncoder().encode(out));
  } catch {
    console.log("ERR");
  }
}

await main();

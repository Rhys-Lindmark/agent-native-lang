// Canonical JSON printer for Deno 2, strict mode, no npm packages.

type Json =
  | { kind: "null" }
  | { kind: "bool"; value: boolean }
  | { kind: "num"; text: string }
  | { kind: "str"; value: string }
  | { kind: "arr"; items: Json[] }
  | { kind: "obj"; entries: Map<string, Json> };

class ParseError extends Error {}

class Parser {
  private s: string;
  private i = 0;

  constructor(s: string) {
    this.s = s;
  }

  parse(): Json {
    this.skipWs();
    const v = this.parseValue();
    this.skipWs();
    if (this.i !== this.s.length) throw new ParseError("trailing");
    return v;
  }

  private skipWs(): void {
    while (this.i < this.s.length) {
      const c = this.s.charCodeAt(this.i);
      if (c === 0x20 || c === 0x09 || c === 0x0a || c === 0x0d) this.i++;
      else break;
    }
  }

  private parseValue(): Json {
    if (this.i >= this.s.length) throw new ParseError("eof");
    const c = this.s[this.i];
    if (c === "{") return this.parseObject();
    if (c === "[") return this.parseArray();
    if (c === '"') return { kind: "str", value: this.parseString() };
    if (c === "t") {
      this.expect("true");
      return { kind: "bool", value: true };
    }
    if (c === "f") {
      this.expect("false");
      return { kind: "bool", value: false };
    }
    if (c === "n") {
      this.expect("null");
      return { kind: "null" };
    }
    if (c === "-" || (c >= "0" && c <= "9")) return this.parseNumber();
    throw new ParseError("value");
  }

  private expect(word: string): void {
    if (!this.s.startsWith(word, this.i)) throw new ParseError("literal");
    this.i += word.length;
  }

  private parseObject(): Json {
    this.i++; // {
    const entries = new Map<string, Json>();
    this.skipWs();
    if (this.i < this.s.length && this.s[this.i] === "}") {
      this.i++;
      return { kind: "obj", entries };
    }
    while (true) {
      this.skipWs();
      if (this.i >= this.s.length || this.s[this.i] !== '"') throw new ParseError("key");
      const key = this.parseString();
      this.skipWs();
      if (this.i >= this.s.length || this.s[this.i] !== ":") throw new ParseError("colon");
      this.i++;
      this.skipWs();
      const val = this.parseValue();
      entries.set(key, val);
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof obj");
      const c = this.s[this.i];
      if (c === ",") {
        this.i++;
        this.skipWs();
        if (this.i < this.s.length && this.s[this.i] === "}") throw new ParseError("trailing comma");
        continue;
      }
      if (c === "}") {
        this.i++;
        return { kind: "obj", entries };
      }
      throw new ParseError("obj sep");
    }
  }

  private parseArray(): Json {
    this.i++; // [
    const items: Json[] = [];
    this.skipWs();
    if (this.i < this.s.length && this.s[this.i] === "]") {
      this.i++;
      return { kind: "arr", items };
    }
    while (true) {
      this.skipWs();
      const v = this.parseValue();
      items.push(v);
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof arr");
      const c = this.s[this.i];
      if (c === ",") {
        this.i++;
        this.skipWs();
        if (this.i < this.s.length && this.s[this.i] === "]") throw new ParseError("trailing comma");
        continue;
      }
      if (c === "]") {
        this.i++;
        return { kind: "arr", items };
      }
      throw new ParseError("arr sep");
    }
  }

  private parseString(): string {
    // this.s[this.i] === '"'
    this.i++;
    let out = "";
    while (true) {
      if (this.i >= this.s.length) throw new ParseError("eof str");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x22) {
        this.i++;
        return out;
      }
      if (c === 0x5c) {
        this.i++;
        if (this.i >= this.s.length) throw new ParseError("eof esc");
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
            if (this.i + 4 > this.s.length) throw new ParseError("u short");
            let code = 0;
            for (let k = 0; k < 4; k++) {
              const h = this.s.charCodeAt(this.i + k);
              let d: number;
              if (h >= 0x30 && h <= 0x39) d = h - 0x30;
              else if (h >= 0x41 && h <= 0x46) d = h - 0x41 + 10;
              else if (h >= 0x61 && h <= 0x66) d = h - 0x61 + 10;
              else throw new ParseError("hex");
              code = code * 16 + d;
            }
            this.i += 4;
            out += String.fromCharCode(code);
            break;
          }
          default:
            throw new ParseError("bad esc");
        }
      } else {
        if (c < 0x20) throw new ParseError("ctrl");
        out += this.s[this.i];
        this.i++;
      }
    }
  }

  private parseNumber(): Json {
    const start = this.i;
    if (this.s[this.i] === "-") {
      this.i++;
      if (this.i >= this.s.length) throw new ParseError("num");
    }
    // int part
    if (this.i >= this.s.length) throw new ParseError("num");
    const c0 = this.s[this.i];
    if (c0 === "0") {
      this.i++;
    } else if (c0 >= "1" && c0 <= "9") {
      this.i++;
      while (this.i < this.s.length) {
        const c = this.s[this.i];
        if (c >= "0" && c <= "9") this.i++;
        else break;
      }
    } else {
      throw new ParseError("num int");
    }
    // frac
    if (this.i < this.s.length && this.s[this.i] === ".") {
      this.i++;
      if (this.i >= this.s.length) throw new ParseError("frac");
      const c = this.s[this.i];
      if (!(c >= "0" && c <= "9")) throw new ParseError("frac digit");
      while (this.i < this.s.length) {
        const d = this.s[this.i];
        if (d >= "0" && d <= "9") this.i++;
        else break;
      }
    }
    // exp
    if (this.i < this.s.length && (this.s[this.i] === "e" || this.s[this.i] === "E")) {
      this.i++;
      if (this.i < this.s.length && (this.s[this.i] === "+" || this.s[this.i] === "-")) this.i++;
      if (this.i >= this.s.length) throw new ParseError("exp");
      const c = this.s[this.i];
      if (!(c >= "0" && c <= "9")) throw new ParseError("exp digit");
      while (this.i < this.s.length) {
        const d = this.s[this.i];
        if (d >= "0" && d <= "9") this.i++;
        else break;
      }
    }
    return { kind: "num", text: this.s.slice(start, this.i) };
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
    else if (code < 0x20) out += "\\u" + code.toString(16).padStart(4, "0");
    else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += s[i] + s[i + 1];
          i++;
          continue;
        }
      }
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      // unpaired low surrogate
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else {
      out += s[i];
    }
  }
  return out + '"';
}

function print(v: Json, indent: number): string {
  switch (v.kind) {
    case "null": return "null";
    case "bool": return v.value ? "true" : "false";
    case "num": return v.text;
    case "str": return encodeString(v.value);
    case "arr": {
      if (v.items.length === 0) return "[]";
      const pad = "  ".repeat(indent + 1);
      const closePad = "  ".repeat(indent);
      const parts = v.items.map((item) => pad + print(item, indent + 1));
      return "[\n" + parts.join(",\n") + "\n" + closePad + "]";
    }
    case "obj": {
      if (v.entries.size === 0) return "{}";
      const keys = Array.from(v.entries.keys()).sort();
      const pad = "  ".repeat(indent + 1);
      const closePad = "  ".repeat(indent);
      const parts = keys.map((k) => pad + encodeString(k) + ": " + print(v.entries.get(k)!, indent + 1));
      return "{\n" + parts.join(",\n") + "\n" + closePad + "}";
    }
  }
}

async function readAllStdin(): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const out = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    out.set(c, off);
    off += c.length;
  }
  return out;
}

async function main(): Promise<void> {
  const buf = await readAllStdin();
  const text = new TextDecoder("utf-8", { fatal: false }).decode(buf);
  let result: Json;
  try {
    result = new Parser(text).parse();
  } catch (e) {
    if (e instanceof ParseError) {
      await Deno.stdout.write(new TextEncoder().encode("ERR\n"));
      return;
    }
    throw e;
  }
  const out = print(result, 0) + "\n";
  await Deno.stdout.write(new TextEncoder().encode(out));
}

if (import.meta.main) {
  await main();
}

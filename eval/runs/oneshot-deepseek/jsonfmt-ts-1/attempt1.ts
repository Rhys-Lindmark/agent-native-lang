// Canonical JSON printer for Deno 2 (strict)
// Reads all stdin, parses exactly one JSON value, prints canonical form or ERR.

type JVal =
  | { kind: "null" }
  | { kind: "bool"; v: boolean }
  | { kind: "num"; text: string }
  | { kind: "str"; v: string }
  | { kind: "arr"; items: JVal[] }
  | { kind: "obj"; entries: Map<string, JVal> };

class ParseError extends Error {}

class Parser {
  s: string;
  i: number;
  n: number;

  constructor(s: string) {
    this.s = s;
    this.i = 0;
    this.n = s.length;
  }

  isWs(c: string): boolean {
    return c === " " || c === "\t" || c === "\r" || c === "\n";
  }

  skipWs(): void {
    while (this.i < this.n && this.isWs(this.s[this.i])) this.i++;
  }

  atEnd(): boolean {
    return this.i >= this.n;
  }

  peek(): string {
    return this.s[this.i];
  }

  parseTop(): JVal {
    this.skipWs();
    if (this.atEnd()) throw new ParseError("empty");
    const v = this.parseValue();
    this.skipWs();
    if (!this.atEnd()) throw new ParseError("trailing");
    return v;
  }

  parseValue(): JVal {
    if (this.atEnd()) throw new ParseError("eof");
    const c = this.peek();
    if (c === "{") return this.parseObject();
    if (c === "[") return this.parseArray();
    if (c === '"') return { kind: "str", v: this.parseString() };
    if (c === "t") {
      this.expectLit("true");
      return { kind: "bool", v: true };
    }
    if (c === "f") {
      this.expectLit("false");
      return { kind: "bool", v: false };
    }
    if (c === "n") {
      this.expectLit("null");
      return { kind: "null" };
    }
    if (c === "-" || (c >= "0" && c <= "9")) return this.parseNumber();
    throw new ParseError("bad value");
  }

  expectLit(lit: string): void {
    if (this.s.slice(this.i, this.i + lit.length) !== lit) {
      throw new ParseError("bad literal");
    }
    this.i += lit.length;
  }

  parseObject(): JVal {
    this.i++; // {
    const entries = new Map<string, JVal>();
    this.skipWs();
    if (this.atEnd()) throw new ParseError("eof in obj");
    if (this.peek() === "}") {
      this.i++;
      return { kind: "obj", entries };
    }
    while (true) {
      this.skipWs();
      if (this.atEnd() || this.peek() !== '"') throw new ParseError("key");
      const key = this.parseString();
      this.skipWs();
      if (this.atEnd() || this.peek() !== ":") throw new ParseError("colon");
      this.i++;
      this.skipWs();
      const val = this.parseValue();
      entries.set(key, val);
      this.skipWs();
      if (this.atEnd()) throw new ParseError("eof in obj");
      const c = this.peek();
      if (c === ",") {
        this.i++;
        this.skipWs();
        if (this.atEnd()) throw new ParseError("eof after comma");
        if (this.peek() === "}") throw new ParseError("trailing comma");
        continue;
      }
      if (c === "}") {
        this.i++;
        return { kind: "obj", entries };
      }
      throw new ParseError("expected , or }");
    }
  }

  parseArray(): JVal {
    this.i++; // [
    const items: JVal[] = [];
    this.skipWs();
    if (this.atEnd()) throw new ParseError("eof in arr");
    if (this.peek() === "]") {
      this.i++;
      return { kind: "arr", items };
    }
    while (true) {
      this.skipWs();
      const val = this.parseValue();
      items.push(val);
      this.skipWs();
      if (this.atEnd()) throw new ParseError("eof in arr");
      const c = this.peek();
      if (c === ",") {
        this.i++;
        this.skipWs();
        if (this.atEnd()) throw new ParseError("eof after comma");
        if (this.peek() === "]") throw new ParseError("trailing comma");
        continue;
      }
      if (c === "]") {
        this.i++;
        return { kind: "arr", items };
      }
      throw new ParseError("expected , or ]");
    }
  }

  parseString(): string {
    // assumes current char is '"'
    this.i++;
    let out = "";
    while (true) {
      if (this.atEnd()) throw new ParseError("eof in string");
      const c = this.s[this.i];
      const code = c.charCodeAt(0);
      if (c === '"') {
        this.i++;
        return out;
      }
      if (c === "\\") {
        this.i++;
        if (this.atEnd()) throw new ParseError("eof escape");
        const e = this.s[this.i];
        this.i++;
        if (e === '"') out += '"';
        else if (e === "\\") out += "\\";
        else if (e === "/") out += "/";
        else if (e === "b") out += "\b";
        else if (e === "f") out += "\f";
        else if (e === "n") out += "\n";
        else if (e === "r") out += "\r";
        else if (e === "t") out += "\t";
        else if (e === "u") {
          if (this.i + 4 > this.n) throw new ParseError("short u");
          const hex = this.s.slice(this.i, this.i + 4);
          if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("bad u");
          this.i += 4;
          out += String.fromCharCode(parseInt(hex, 16));
        } else {
          throw new ParseError("bad escape");
        }
        continue;
      }
      if (code < 0x20) throw new ParseError("control in string");
      out += c;
      this.i++;
    }
  }

  parseNumber(): JVal {
    const start = this.i;
    if (this.peek() === "-") this.i++;
    if (this.atEnd()) throw new ParseError("num eof");
    const c0 = this.peek();
    if (c0 === "0") {
      this.i++;
    } else if (c0 >= "1" && c0 <= "9") {
      this.i++;
      while (!this.atEnd() && this.peek() >= "0" && this.peek() <= "9") this.i++;
    } else {
      throw new ParseError("bad num");
    }
    if (!this.atEnd() && this.peek() === ".") {
      this.i++;
      if (this.atEnd() || !(this.peek() >= "0" && this.peek() <= "9")) {
        throw new ParseError("bad frac");
      }
      while (!this.atEnd() && this.peek() >= "0" && this.peek() <= "9") this.i++;
    }
    if (!this.atEnd() && (this.peek() === "e" || this.peek() === "E")) {
      this.i++;
      if (!this.atEnd() && (this.peek() === "+" || this.peek() === "-")) this.i++;
      if (this.atEnd() || !(this.peek() >= "0" && this.peek() <= "9")) {
        throw new ParseError("bad exp");
      }
      while (!this.atEnd() && this.peek() >= "0" && this.peek() <= "9") this.i++;
    }
    const text = this.s.slice(start, this.i);
    return { kind: "num", text };
  }
}

function encodeString(s: string): string {
  let out = '"';
  for (let idx = 0; idx < s.length; idx++) {
    const code = s.charCodeAt(idx);
    if (code === 0x22) out += '\\"';
    else if (code === 0x5c) out += "\\\\";
    else if (code === 0x0a) out += "\\n";
    else if (code === 0x09) out += "\\t";
    else if (code === 0x0d) out += "\\r";
    else if (code < 0x20) {
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate: check for valid low
      if (idx + 1 < s.length) {
        const next = s.charCodeAt(idx + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += s[idx];
          out += s[idx + 1];
          idx++;
          continue;
        }
      }
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      // lone low surrogate
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else {
      out += s[idx];
    }
  }
  return out + '"';
}

function printValue(v: JVal, indent: number): string {
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (v.kind) {
    case "null":
      return "null";
    case "bool":
      return v.v ? "true" : "false";
    case "num":
      return v.text;
    case "str":
      return encodeString(v.v);
    case "arr": {
      if (v.items.length === 0) return "[]";
      const parts = v.items.map((it) => padInner + printValue(it, indent + 1));
      return "[\n" + parts.join(",\n") + "\n" + pad + "]";
    }
    case "obj": {
      if (v.entries.size === 0) return "{}";
      const keys = Array.from(v.entries.keys());
      keys.sort();
      const parts = keys.map((k) => {
        const val = v.entries.get(k)!;
        return padInner + encodeString(k) + ": " + printValue(val, indent + 1);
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
    if (n === 0) continue;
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
  let text: string;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(all);
  } catch {
    console.log("ERR");
    return;
  }
  try {
    const parser = new Parser(text);
    const val = parser.parseTop();
    console.log(printValue(val, 0));
  } catch (e) {
    if (e instanceof ParseError) {
      console.log("ERR");
    } else {
      console.log("ERR");
    }
  }
}

await main();

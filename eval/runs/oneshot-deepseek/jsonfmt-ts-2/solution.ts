// Canonical JSON printer
// Reads one JSON document from stdin, prints canonical form or ERR.

const WS = new Set([0x20, 0x09, 0x0a, 0x0d]);

class ParseError extends Error {}

class Parser {
  s: string;
  i: number;

  constructor(s: string) {
    this.s = s;
    this.i = 0;
  }

  peek(): number {
    return this.i < this.s.length ? this.s.charCodeAt(this.i) : -1;
  }

  skipWs() {
    while (this.i < this.s.length) {
      const c = this.s.charCodeAt(this.i);
      if (WS.has(c)) this.i++;
      else break;
    }
  }

  parseValue(): unknown {
    this.skipWs();
    const c = this.peek();
    if (c === -1) throw new ParseError("eof");
    if (c === 0x7b) return this.parseObject();
    if (c === 0x5b) return this.parseArray();
    if (c === 0x22) return this.parseString();
    if (c === 0x74) return this.parseLiteral("true", true);
    if (c === 0x66) return this.parseLiteral("false", false);
    if (c === 0x6e) return this.parseLiteral("null", null);
    if (c === 0x2d || (c >= 0x30 && c <= 0x39)) return this.parseNumber();
    throw new ParseError("unexpected");
  }

  parseLiteral(word: string, val: unknown): unknown {
    if (this.s.startsWith(word, this.i)) {
      this.i += word.length;
      return val;
    }
    throw new ParseError("bad literal");
  }

  parseNumber(): string {
    const start = this.i;
    const s = this.s;
    let i = this.i;
    if (i < s.length && s.charCodeAt(i) === 0x2d) i++;
    if (i >= s.length) throw new ParseError("num");
    let c = s.charCodeAt(i);
    if (c === 0x30) {
      i++;
    } else if (c >= 0x31 && c <= 0x39) {
      i++;
      while (i < s.length) {
        c = s.charCodeAt(i);
        if (c >= 0x30 && c <= 0x39) i++;
        else break;
      }
    } else {
      throw new ParseError("num");
    }
    if (i < s.length && s.charCodeAt(i) === 0x2e) {
      i++;
      if (i >= s.length) throw new ParseError("num");
      c = s.charCodeAt(i);
      if (!(c >= 0x30 && c <= 0x39)) throw new ParseError("num");
      while (i < s.length) {
        c = s.charCodeAt(i);
        if (c >= 0x30 && c <= 0x39) i++;
        else break;
      }
    }
    if (i < s.length) {
      c = s.charCodeAt(i);
      if (c === 0x65 || c === 0x45) {
        i++;
        if (i < s.length) {
          c = s.charCodeAt(i);
          if (c === 0x2b || c === 0x2d) i++;
        }
        if (i >= s.length) throw new ParseError("num");
        c = s.charCodeAt(i);
        if (!(c >= 0x30 && c <= 0x39)) throw new ParseError("num");
        while (i < s.length) {
          c = s.charCodeAt(i);
          if (c >= 0x30 && c <= 0x39) i++;
          else break;
        }
      }
    }
    this.i = i;
    return s.slice(start, i);
  }

  parseString(): string {
    const s = this.s;
    let i = this.i;
    if (s.charCodeAt(i) !== 0x22) throw new ParseError("str");
    i++;
    let out = "";
    while (true) {
      if (i >= s.length) throw new ParseError("str eof");
      const c = s.charCodeAt(i);
      if (c === 0x22) {
        i++;
        this.i = i;
        return out;
      }
      if (c < 0x20) throw new ParseError("ctrl");
      if (c === 0x5c) {
        i++;
        if (i >= s.length) throw new ParseError("esc eof");
        const e = s.charCodeAt(i);
        i++;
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
            if (i + 4 > s.length) throw new ParseError("u");
            let cp = 0;
            for (let k = 0; k < 4; k++) {
              const h = s.charCodeAt(i + k);
              let d: number;
              if (h >= 0x30 && h <= 0x39) d = h - 0x30;
              else if (h >= 0x61 && h <= 0x66) d = h - 0x61 + 10;
              else if (h >= 0x41 && h <= 0x46) d = h - 0x41 + 10;
              else throw new ParseError("hex");
              cp = cp * 16 + d;
            }
            i += 4;
            out += String.fromCharCode(cp);
            break;
          }
          default:
            throw new ParseError("bad esc");
        }
      } else {
        out += s[i];
        i++;
      }
    }
  }

  parseArray(): unknown[] {
    let i = this.i;
    if (this.s.charCodeAt(i) !== 0x5b) throw new ParseError("arr");
    i++;
    this.i = i;
    const arr: unknown[] = [];
    this.skipWs();
    if (this.peek() === 0x5d) {
      this.i++;
      return arr;
    }
    while (true) {
      const v = this.parseValue();
      arr.push(v);
      this.skipWs();
      const c = this.peek();
      if (c === 0x2c) {
        this.i++;
        this.skipWs();
        if (this.peek() === 0x5d) throw new ParseError("trailing comma");
        continue;
      }
      if (c === 0x5d) {
        this.i++;
        return arr;
      }
      throw new ParseError("arr sep");
    }
  }

  parseObject(): Map<string, unknown> {
    let i = this.i;
    if (this.s.charCodeAt(i) !== 0x7b) throw new ParseError("obj");
    i++;
    this.i = i;
    const map = new Map<string, unknown>();
    this.skipWs();
    if (this.peek() === 0x7d) {
      this.i++;
      return map;
    }
    while (true) {
      this.skipWs();
      if (this.peek() !== 0x22) throw new ParseError("key");
      const key = this.parseString();
      this.skipWs();
      if (this.peek() !== 0x3a) throw new ParseError("colon");
      this.i++;
      const val = this.parseValue();
      map.set(key, val);
      this.skipWs();
      const c = this.peek();
      if (c === 0x2c) {
        this.i++;
        this.skipWs();
        if (this.peek() === 0x7d) throw new ParseError("trailing comma");
        continue;
      }
      if (c === 0x7d) {
        this.i++;
        return map;
      }
      throw new ParseError("obj sep");
    }
  }
}

function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c === 0x22) out += '\\"';
    else if (c === 0x5c) out += "\\\\";
    else if (c === 0x0a) out += "\\n";
    else if (c === 0x09) out += "\\t";
    else if (c === 0x0d) out += "\\r";
    else if (c < 0x20) out += "\\u" + c.toString(16).padStart(4, "0");
    else if (c >= 0xd800 && c <= 0xdbff) {
      if (i + 1 < s.length) {
        const d = s.charCodeAt(i + 1);
        if (d >= 0xdc00 && d <= 0xdfff) {
          out += s[i];
          out += s[i + 1];
          i++;
          continue;
        }
      }
      out += "\\u" + c.toString(16).padStart(4, "0");
    } else if (c >= 0xdc00 && c <= 0xdfff) {
      out += "\\u" + c.toString(16).padStart(4, "0");
    } else {
      out += s[i];
    }
  }
  return out + '"';
}

function printValue(v: unknown, indent: number, out: string[]): void {
  if (v === null) {
    out.push("null");
  } else if (typeof v === "boolean") {
    out.push(v ? "true" : "false");
  } else if (typeof v === "string") {
    out.push(encodeString(v));
  } else if (typeof v === "number") {
    out.push(String(v));
  } else if (Array.isArray(v)) {
    if (v.length === 0) {
      out.push("[]");
      return;
    }
    const pad = "  ".repeat(indent + 1);
    out.push("[\n");
    for (let k = 0; k < v.length; k++) {
      out.push(pad);
      printValue(v[k], indent + 1, out);
      if (k < v.length - 1) out.push(",\n");
      else out.push("\n");
    }
    out.push("  ".repeat(indent) + "]");
  } else if (v instanceof Map) {
    if (v.size === 0) {
      out.push("{}");
      return;
    }
    const keys = [...v.keys()].sort();
    const pad = "  ".repeat(indent + 1);
    out.push("{\n");
    for (let k = 0; k < keys.length; k++) {
      out.push(pad);
      out.push(encodeString(keys[k]));
      out.push(": ");
      printValue(v.get(keys[k]), indent + 1, out);
      if (k < keys.length - 1) out.push(",\n");
      else out.push("\n");
    }
    out.push("  ".repeat(indent) + "}");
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
  const bytes = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    bytes.set(c, off);
    off += c.length;
  }

  let text: string;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    console.log("ERR");
    return;
  }
  const parser = new Parser(text);
  try {
    parser.skipWs();
    if (parser.peek() === -1) throw new ParseError("empty");
    const val = parser.parseValue();
    parser.skipWs();
    if (parser.i !== text.length) throw new ParseError("trailing");
    const out: string[] = [];
    printValue(val, 0, out);
    out.push("\n");
    await Deno.stdout.write(new TextEncoder().encode(out.join("")));
  } catch (e) {
    if (e instanceof ParseError) {
      console.log("ERR");
    } else {
      console.log("ERR");
    }
  }
}

await main();

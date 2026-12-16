// Canonical JSON printer for Deno 2, strict mode, no npm packages.

interface JsonNode {
  kind: "null" | "true" | "false" | "number" | "string" | "array" | "object";
  // For numbers: raw text. For strings: decoded value.
  value?: string;
  // For arrays: elements. For objects: sorted [key, value] pairs.
  items?: JsonNode[];
  members?: [string, JsonNode][];
}

class ParseError extends Error {}

class Parser {
  private s: string;
  private i: number = 0;
  private n: number;

  constructor(input: string) {
    this.s = input;
    this.n = input.length;
  }

  parse(): JsonNode {
    this.skipWs();
    const v = this.parseValue();
    this.skipWs();
    if (this.i !== this.n) throw new ParseError("trailing garbage");
    return v;
  }

  private skipWs(): void {
    while (this.i < this.n) {
      const c = this.s.charCodeAt(this.i);
      if (c === 0x20 || c === 0x09 || c === 0x0a || c === 0x0d) {
        this.i++;
      } else {
        break;
      }
    }
  }

  private parseValue(): JsonNode {
    if (this.i >= this.n) throw new ParseError("unexpected end");
    const c = this.s[this.i];
    switch (c) {
      case "{":
        return this.parseObject();
      case "[":
        return this.parseArray();
      case '"':
        return { kind: "string", value: this.parseString() };
      case "t":
        this.expect("true");
        return { kind: "true" };
      case "f":
        this.expect("false");
        return { kind: "false" };
      case "n":
        this.expect("null");
        return { kind: "null" };
      default:
        if (c === "-" || (c >= "0" && c <= "9")) {
          return this.parseNumber();
        }
        throw new ParseError("unexpected character");
    }
  }

  private expect(word: string): void {
    if (this.s.startsWith(word, this.i)) {
      this.i += word.length;
    } else {
      throw new ParseError("expected " + word);
    }
  }

  private parseObject(): JsonNode {
    this.i++; // {
    this.skipWs();
    const members: [string, JsonNode][] = [];
    const index = new Map<string, number>();
    if (this.i < this.n && this.s[this.i] === "}") {
      this.i++;
      return { kind: "object", members };
    }
    while (true) {
      this.skipWs();
      if (this.i >= this.n || this.s[this.i] !== '"') {
        throw new ParseError("expected string key");
      }
      const key = this.parseString();
      this.skipWs();
      if (this.i >= this.n || this.s[this.i] !== ":") {
        throw new ParseError("expected colon");
      }
      this.i++;
      this.skipWs();
      const val = this.parseValue();
      const existing = index.get(key);
      if (existing !== undefined) {
        members[existing][1] = val;
      } else {
        index.set(key, members.length);
        members.push([key, val]);
      }
      this.skipWs();
      if (this.i >= this.n) throw new ParseError("unexpected end in object");
      const c = this.s[this.i];
      if (c === ",") {
        this.i++;
        continue;
      } else if (c === "}") {
        this.i++;
        break;
      } else {
        throw new ParseError("expected , or }");
      }
    }
    members.sort((a, b) => {
      const ka = a[0];
      const kb = b[0];
      if (ka < kb) return -1;
      if (ka > kb) return 1;
      return 0;
    });
    return { kind: "object", members };
  }

  private parseArray(): JsonNode {
    this.i++; // [
    this.skipWs();
    const items: JsonNode[] = [];
    if (this.i < this.n && this.s[this.i] === "]") {
      this.i++;
      return { kind: "array", items };
    }
    while (true) {
      this.skipWs();
      const val = this.parseValue();
      items.push(val);
      this.skipWs();
      if (this.i >= this.n) throw new ParseError("unexpected end in array");
      const c = this.s[this.i];
      if (c === ",") {
        this.i++;
        continue;
      } else if (c === "]") {
        this.i++;
        break;
      } else {
        throw new ParseError("expected , or ]");
      }
    }
    return { kind: "array", items };
  }

  private parseString(): string {
    // assumes this.s[this.i] === '"'
    this.i++;
    const out: number[] = []; // code units
    while (true) {
      if (this.i >= this.n) throw new ParseError("unterminated string");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x22) {
        this.i++;
        break;
      } else if (c === 0x5c) {
        this.i++;
        if (this.i >= this.n) throw new ParseError("unterminated escape");
        const e = this.s[this.i];
        this.i++;
        switch (e) {
          case '"':
            out.push(0x22);
            break;
          case "\\":
            out.push(0x5c);
            break;
          case "/":
            out.push(0x2f);
            break;
          case "b":
            out.push(0x08);
            break;
          case "f":
            out.push(0x0c);
            break;
          case "n":
            out.push(0x0a);
            break;
          case "r":
            out.push(0x0d);
            break;
          case "t":
            out.push(0x09);
            break;
          case "u": {
            if (this.i + 4 > this.n) throw new ParseError("bad unicode escape");
            let cp = 0;
            for (let k = 0; k < 4; k++) {
              const h = this.s.charCodeAt(this.i + k);
              let d: number;
              if (h >= 0x30 && h <= 0x39) d = h - 0x30;
              else if (h >= 0x41 && h <= 0x46) d = h - 0x41 + 10;
              else if (h >= 0x61 && h <= 0x66) d = h - 0x61 + 10;
              else throw new ParseError("bad hex digit");
              cp = cp * 16 + d;
            }
            this.i += 4;
            out.push(cp);
            break;
          }
          default:
            throw new ParseError("unknown escape");
        }
      } else if (c < 0x20) {
        throw new ParseError("raw control character in string");
      } else {
        out.push(c);
        this.i++;
      }
    }
    // Convert code units to string
    let result = "";
    const chunk = 4096;
    for (let k = 0; k < out.length; k += chunk) {
      result += String.fromCharCode(...out.slice(k, k + chunk));
    }
    return result;
  }

  private parseNumber(): JsonNode {
    const start = this.i;
    if (this.i < this.n && this.s[this.i] === "-") {
      this.i++;
    }
    if (this.i >= this.n) throw new ParseError("bad number");
    const c0 = this.s[this.i];
    if (c0 === "0") {
      this.i++;
    } else if (c0 >= "1" && c0 <= "9") {
      this.i++;
      while (this.i < this.n) {
        const c = this.s[this.i];
        if (c >= "0" && c <= "9") this.i++;
        else break;
      }
    } else {
      throw new ParseError("bad number");
    }
    if (this.i < this.n && this.s[this.i] === ".") {
      this.i++;
      if (this.i >= this.n) throw new ParseError("bad fraction");
      const c = this.s[this.i];
      if (!(c >= "0" && c <= "9")) throw new ParseError("bad fraction");
      while (this.i < this.n) {
        const cc = this.s[this.i];
        if (cc >= "0" && cc <= "9") this.i++;
        else break;
      }
    }
    if (this.i < this.n && (this.s[this.i] === "e" || this.s[this.i] === "E")) {
      this.i++;
      if (this.i < this.n && (this.s[this.i] === "+" || this.s[this.i] === "-")) {
        this.i++;
      }
      if (this.i >= this.n) throw new ParseError("bad exponent");
      const c = this.s[this.i];
      if (!(c >= "0" && c <= "9")) throw new ParseError("bad exponent");
      while (this.i < this.n) {
        const cc = this.s[this.i];
        if (cc >= "0" && cc <= "9") this.i++;
        else break;
      }
    }
    return { kind: "number", value: this.s.slice(start, this.i) };
  }
}

function escapeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c === 0x22) {
      out += '\\"';
    } else if (c === 0x5c) {
      out += "\\\\";
    } else if (c === 0x0a) {
      out += "\\n";
    } else if (c === 0x09) {
      out += "\\t";
    } else if (c === 0x0d) {
      out += "\\r";
    } else if (c < 0x20) {
      out += "\\u" + c.toString(16).padStart(4, "0");
    } else if (c >= 0xd800 && c <= 0xdbff) {
      // high surrogate; check for valid low surrogate
      if (i + 1 < s.length) {
        const c2 = s.charCodeAt(i + 1);
        if (c2 >= 0xdc00 && c2 <= 0xdfff) {
          out += s[i] + s[i + 1];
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
  out += '"';
  return out;
}

function printNode(node: JsonNode, indent: number): string {
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (node.kind) {
    case "null":
      return "null";
    case "true":
      return "true";
    case "false":
      return "false";
    case "number":
      return node.value!;
    case "string":
      return escapeString(node.value!);
    case "array": {
      const items = node.items!;
      if (items.length === 0) return "[]";
      const parts: string[] = [];
      for (const item of items) {
        parts.push(padInner + printNode(item, indent + 1));
      }
      return "[\n" + parts.join(",\n") + "\n" + pad + "]";
    }
    case "object": {
      const members = node.members!;
      if (members.length === 0) return "{}";
      const parts: string[] = [];
      for (const [k, v] of members) {
        parts.push(padInner + escapeString(k) + ": " + printNode(v, indent + 1));
      }
      return "{\n" + parts.join(",\n") + "\n" + pad + "}";
    }
  }
}

function main(): void {
  const decoder = new TextDecoder("utf-8", { fatal: false });
  const buf = new Uint8Array(65536);
  const chunks: Uint8Array[] = [];
  let total = 0;
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    const slice = buf.slice(0, n);
    chunks.push(slice);
    total += n;
  }
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  let input: string;
  try {
    input = decoder.decode(all);
  } catch {
    console.log("ERR");
    return;
  }
  try {
    const p = new Parser(input);
    const node = p.parse();
    const out = printNode(node, 0);
    console.log(out);
  } catch (e) {
    if (e instanceof ParseError) {
      console.log("ERR");
    } else {
      console.log("ERR");
    }
  }
}

main();

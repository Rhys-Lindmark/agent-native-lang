// JSON canonical formatter (see spec.md).
// Reads one RFC 8259 JSON text from stdin and prints it in canonical form,
// or prints ERR if the input is not exactly one valid JSON value.

class JsonError extends Error {}

type Value =
  | { readonly kind: "object"; readonly members: Map<string, Value> }
  | { readonly kind: "array"; readonly items: Value[] }
  | { readonly kind: "string"; readonly value: string }
  | { readonly kind: "atom"; readonly text: string }; // number text, true, false, null

function isDigit(c: string): boolean {
  return c.length === 1 && c >= "0" && c <= "9";
}

function isHexDigit(c: string): boolean {
  return /^[0-9a-fA-F]$/.test(c);
}

class Parser {
  private pos = 0;
  private readonly s: string;

  constructor(s: string) {
    this.s = s;
  }

  parseDocument(): Value {
    const v = this.parseValue();
    this.skipWs();
    if (this.pos !== this.s.length) {
      throw new JsonError("trailing garbage");
    }
    return v;
  }

  private skipWs(): void {
    while (this.pos < this.s.length) {
      const c = this.s[this.pos];
      if (c === " " || c === "\t" || c === "\r" || c === "\n") {
        this.pos++;
      } else {
        break;
      }
    }
  }

  private peek(): string {
    return this.pos < this.s.length ? this.s[this.pos] : "";
  }

  private parseValue(): Value {
    this.skipWs();
    const c = this.peek();
    switch (c) {
      case "{":
        return this.parseObject();
      case "[":
        return this.parseArray();
      case '"':
        return { kind: "string", value: this.parseString() };
      case "t":
        this.expectWord("true");
        return { kind: "atom", text: "true" };
      case "f":
        this.expectWord("false");
        return { kind: "atom", text: "false" };
      case "n":
        this.expectWord("null");
        return { kind: "atom", text: "null" };
      default:
        if (c === "-" || isDigit(c)) {
          return { kind: "atom", text: this.parseNumber() };
        }
        throw new JsonError("unexpected character");
    }
  }

  private expectWord(word: string): void {
    if (this.s.startsWith(word, this.pos)) {
      this.pos += word.length;
    } else {
      throw new JsonError("bad literal");
    }
  }

  private digits(): void {
    while (isDigit(this.peek())) {
      this.pos++;
    }
  }

  private parseNumber(): string {
    const start = this.pos;
    if (this.peek() === "-") {
      this.pos++;
    }
    if (this.peek() === "0") {
      this.pos++;
    } else if (isDigit(this.peek())) {
      this.digits();
    } else {
      throw new JsonError("bad number");
    }
    if (this.peek() === ".") {
      this.pos++;
      if (!isDigit(this.peek())) {
        throw new JsonError("bad fraction");
      }
      this.digits();
    }
    if (this.peek() === "e" || this.peek() === "E") {
      this.pos++;
      if (this.peek() === "+" || this.peek() === "-") {
        this.pos++;
      }
      if (!isDigit(this.peek())) {
        throw new JsonError("bad exponent");
      }
      this.digits();
    }
    return this.s.slice(start, this.pos);
  }

  // Expects the opening quote at this.pos.
  private parseString(): string {
    this.pos++;
    let out = "";
    for (;;) {
      if (this.pos >= this.s.length) {
        throw new JsonError("unterminated string");
      }
      const c = this.s[this.pos];
      if (c === '"') {
        this.pos++;
        return out;
      }
      if (c === "\\") {
        out += this.parseEscape();
        continue;
      }
      if (c.charCodeAt(0) < 0x20) {
        throw new JsonError("raw control character in string");
      }
      out += c;
      this.pos++;
    }
  }

  // Expects the backslash at this.pos; returns the decoded text.
  private parseEscape(): string {
    this.pos++;
    if (this.pos >= this.s.length) {
      throw new JsonError("bad escape");
    }
    const c = this.s[this.pos];
    this.pos++;
    switch (c) {
      case '"':
        return '"';
      case "\\":
        return "\\";
      case "/":
        return "/";
      case "b":
        return "\b";
      case "f":
        return "\f";
      case "n":
        return "\n";
      case "r":
        return "\r";
      case "t":
        return "\t";
      case "u": {
        const cu = this.hex4();
        if (cu >= 0xd800 && cu <= 0xdbff && this.s[this.pos] === "\\" && this.s[this.pos + 1] === "u") {
          const save = this.pos;
          this.pos += 2;
          const lo = this.hex4();
          if (lo >= 0xdc00 && lo <= 0xdfff) {
            return String.fromCharCode(cu, lo);
          }
          this.pos = save; // not a pair: leave the next escape to be parsed normally
        }
        // A lone surrogate stays as a single code unit; the encoder escapes it.
        return String.fromCharCode(cu);
      }
      default:
        throw new JsonError("unknown escape");
    }
  }

  // Reads 4 hex digits at this.pos and advances past them.
  private hex4(): number {
    if (this.pos + 4 > this.s.length) {
      throw new JsonError("short unicode escape");
    }
    let v = 0;
    for (let k = 0; k < 4; k++) {
      const h = this.s[this.pos + k];
      if (!isHexDigit(h)) {
        throw new JsonError("bad unicode escape");
      }
      v = v * 16 + parseInt(h, 16);
    }
    this.pos += 4;
    return v;
  }

  // Expects the opening brace at this.pos.
  private parseObject(): Value {
    this.pos++;
    const members = new Map<string, Value>();
    this.skipWs();
    if (this.peek() === "}") {
      this.pos++;
      return { kind: "object", members };
    }
    for (;;) {
      this.skipWs();
      if (this.peek() !== '"') {
        throw new JsonError("expected key");
      }
      const key = this.parseString();
      this.skipWs();
      if (this.peek() !== ":") {
        throw new JsonError("expected colon");
      }
      this.pos++;
      const value = this.parseValue();
      members.set(key, value); // last duplicate wins
      this.skipWs();
      const c = this.peek();
      if (c === ",") {
        this.pos++;
        continue;
      }
      if (c === "}") {
        this.pos++;
        return { kind: "object", members };
      }
      throw new JsonError("expected , or }");
    }
  }

  // Expects the opening bracket at this.pos.
  private parseArray(): Value {
    this.pos++;
    const items: Value[] = [];
    this.skipWs();
    if (this.peek() === "]") {
      this.pos++;
      return { kind: "array", items };
    }
    for (;;) {
      items.push(this.parseValue());
      this.skipWs();
      const c = this.peek();
      if (c === ",") {
        this.pos++;
        continue;
      }
      if (c === "]") {
        this.pos++;
        return { kind: "array", items };
      }
      throw new JsonError("expected , or ]");
    }
  }
}

function hex4Lower(c: number): string {
  return "\\u" + c.toString(16).padStart(4, "0");
}

// Encodes a JS string (UTF-16 code units) as a canonical JSON string literal.
function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c >= 0xd800 && c <= 0xdbff) {
      const next = i + 1 < s.length ? s.charCodeAt(i + 1) : 0;
      if (next >= 0xdc00 && next <= 0xdfff) {
        out += s[i] + s[i + 1];
        i++;
      } else {
        out += hex4Lower(c); // unpaired high surrogate
      }
      continue;
    }
    if (c >= 0xdc00 && c <= 0xdfff) {
      out += hex4Lower(c); // unpaired low surrogate
      continue;
    }
    switch (c) {
      case 0x22:
        out += '\\"';
        break;
      case 0x5c:
        out += "\\\\";
        break;
      case 0x0a:
        out += "\\n";
        break;
      case 0x09:
        out += "\\t";
        break;
      case 0x0d:
        out += "\\r";
        break;
      default:
        if (c < 0x20) {
          out += hex4Lower(c);
        } else {
          out += s[i];
        }
    }
  }
  return out + '"';
}

function format(v: Value, level: number): string {
  const pad = "  ".repeat(level + 1);
  const closePad = "  ".repeat(level);
  switch (v.kind) {
    case "string":
      return encodeString(v.value);
    case "atom":
      return v.text;
    case "array": {
      if (v.items.length === 0) {
        return "[]";
      }
      const lines = v.items.map((item) => pad + format(item, level + 1));
      return "[\n" + lines.join(",\n") + "\n" + closePad + "]";
    }
    case "object": {
      if (v.members.size === 0) {
        return "{}";
      }
      const keys = Array.from(v.members.keys()).sort(); // default sort: UTF-16 code units
      const lines = keys.map((k) => {
        const member = v.members.get(k) as Value;
        return pad + encodeString(k) + ": " + format(member, level + 1);
      });
      return "{\n" + lines.join(",\n") + "\n" + closePad + "}";
    }
  }
}

async function readAllStdin(): Promise<Uint8Array> {
  const chunks: Uint8Array[] = [];
  let total = 0;
  for await (const chunk of Deno.stdin.readable) {
    chunks.push(chunk);
    total += chunk.byteLength;
  }
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) {
    all.set(c, off);
    off += c.byteLength;
  }
  return all;
}

async function writeOut(text: string): Promise<void> {
  const bytes = new TextEncoder().encode(text);
  let off = 0;
  while (off < bytes.length) {
    off += await Deno.stdout.write(bytes.subarray(off));
  }
}

async function main(): Promise<void> {
  const bytes = await readAllStdin();
  let text: string;
  try {
    // fatal: invalid UTF-8 is not JSON; ignoreBOM: a BOM is not whitespace, so keep it.
    text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
  } catch {
    await writeOut("ERR\n");
    return;
  }
  try {
    const root = new Parser(text).parseDocument();
    await writeOut(format(root, 0) + "\n");
  } catch (e) {
    if (e instanceof JsonError) {
      await writeOut("ERR\n");
    } else {
      throw e;
    }
  }
}

main();

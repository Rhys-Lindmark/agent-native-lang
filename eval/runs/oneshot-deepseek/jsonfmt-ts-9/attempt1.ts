// Canonical JSON printer for Deno 2 (strict)

type JValue =
  | { kind: "null" }
  | { kind: "bool"; value: boolean }
  | { kind: "number"; text: string }
  | { kind: "string"; value: string }
  | { kind: "array"; items: JValue[] }
  | { kind: "object"; entries: Map<string, JValue> };

class ParseError extends Error {}

class Parser {
  private s: string;
  private i: number;

  constructor(s: string) {
    this.s = s;
    this.i = 0;
  }

  parse(): JValue {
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

  private parseValue(): JValue {
    if (this.i >= this.s.length) throw new ParseError("eof");
    const c = this.s[this.i];
    if (c === "{") return this.parseObject();
    if (c === "[") return this.parseArray();
    if (c === '"') return { kind: "string", value: this.parseString() };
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
    throw new ParseError("unexpected");
  }

  private expect(word: string): void {
    if (this.s.substr(this.i, word.length) !== word) throw new ParseError("kw");
    this.i += word.length;
  }

  private parseObject(): JValue {
    this.i++; // {
    const entries = new Map<string, JValue>();
    this.skipWs();
    if (this.i < this.s.length && this.s[this.i] === "}") {
      this.i++;
      return { kind: "object", entries };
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
      if (this.i >= this.s.length) throw new ParseError("eof");
      const c = this.s[this.i];
      if (c === ",") {
        this.i++;
        continue;
      }
      if (c === "}") {
        this.i++;
        return { kind: "object", entries };
      }
      throw new ParseError("sep");
    }
  }

  private parseArray(): JValue {
    this.i++; // [
    const items: JValue[] = [];
    this.skipWs();
    if (this.i < this.s.length && this.s[this.i] === "]") {
      this.i++;
      return { kind: "array", items };
    }
    while (true) {
      this.skipWs();
      const val = this.parseValue();
      items.push(val);
      this.skipWs();
      if (this.i >= this.s.length) throw new ParseError("eof");
      const c = this.s[this.i];
      if (c === ",") {
        this.i++;
        continue;
      }
      if (c === "]") {
        this.i++;
        return { kind: "array", items };
      }
      throw new ParseError("sep");
    }
  }

  private parseString(): string {
    // assumes current char is '"'
    this.i++;
    let out = "";
    while (true) {
      if (this.i >= this.s.length) throw new ParseError("eof-str");
      const c = this.s.charCodeAt(this.i);
      if (c === 0x22) {
        this.i++;
        return out;
      }
      if (c === 0x5c) {
        this.i++;
        if (this.i >= this.s.length) throw new ParseError("eof-esc");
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
            if (this.i + 4 > this.s.length) throw new ParseError("hex");
            const hex = this.s.substr(this.i, 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("hex");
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

  private parseNumber(): JValue {
    const start = this.i;
    if (this.s[this.i] === "-") this.i++;
    if (this.i >= this.s.length) throw new ParseError("num");
    const c = this.s[this.i];
    if (c === "0") {
      this.i++;
    } else if (c >= "1" && c <= "9") {
      this.i++;
      while (this.i < this.s.length) {
        const d = this.s[this.i];
        if (d >= "0" && d <= "9") this.i++;
        else break;
      }
    } else {
      throw new ParseError("num");
    }
    if (this.i < this.s.length && this.s[this.i] === ".") {
      this.i++;
      if (this.i >= this.s.length) throw new ParseError("num");
      let d = this.s[this.i];
      if (!(d >= "0" && d <= "9")) throw new ParseError("num");
      this.i++;
      while (this.i < this.s.length) {
        const e = this.s[this.i];
        if (e >= "0" && e <= "9") this.i++;
        else break;
      }
    }
    if (this.i < this.s.length) {
      const e = this.s[this.i];
      if (e === "e" || e === "E") {
        this.i++;
        if (this.i < this.s.length) {
          const sign = this.s[this.i];
          if (sign === "+" || sign === "-") this.i++;
        }
        if (this.i >= this.s.length) throw new ParseError("num");
        let d = this.s[this.i];
        if (!(d >= "0" && d <= "9")) throw new ParseError("num");
        this.i++;
        while (this.i < this.s.length) {
          const f = this.s[this.i];
          if (f >= "0" && f <= "9") this.i++;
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
    else if (code < 0x20) out += "\\u" + code.toString(16).padStart(4, "0");
    else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate; check next
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          out += s[i];
          out += s[i + 1];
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

function printValue(v: JValue, indent: number, out: string[]): void {
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (v.kind) {
    case "null":
      out.push(pad + "null");
      break;
    case "bool":
      out.push(pad + (v.value ? "true" : "false"));
      break;
    case "number":
      out.push(pad + v.text);
      break;
    case "string":
      out.push(pad + encodeString(v.value));
      break;
    case "array": {
      if (v.items.length === 0) {
        out.push(pad + "[]");
        break;
      }
      out.push(pad + "[");
      for (let i = 0; i < v.items.length; i++) {
        const sub: string[] = [];
        printValue(v.items[i], indent + 1, sub);
        if (i < v.items.length - 1) sub[sub.length - 1] += ",";
        out.push(...sub);
      }
      out.push(pad + "]");
      break;
    }
    case "object": {
      if (v.entries.size === 0) {
        out.push(pad + "{}");
        break;
      }
      out.push(pad + "{");
      const keys = Array.from(v.entries.keys());
      keys.sort();
      for (let i = 0; i < keys.length; i++) {
        const k = keys[i];
        const val = v.entries.get(k)!;
        const sub: string[] = [];
        printValue(val, indent + 1, sub);
        // sub[0] begins with padInner; replace with key prefix
        const first = padInner + encodeString(k) + ": " + sub[0].substring(padInner.length);
        sub[0] = first;
        if (i < keys.length - 1) sub[sub.length - 1] += ",";
        out.push(...sub);
      }
      out.push(pad + "}");
      break;
    }
  }
}

async function main(): Promise<void> {
  const data = await new Response(Deno.stdin.readable).text();
  let result: string;
  try {
    const parser = new Parser(data);
    const value = parser.parse();
    const out: string[] = [];
    printValue(value, 0, out);
    result = out.join("\n") + "\n";
  } catch (_e) {
    result = "ERR\n";
  }
  await Deno.stdout.write(new TextEncoder().encode(result));
}

await main();

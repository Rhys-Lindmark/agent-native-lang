import * as fs from "node:fs";

type JsonValue =
  | { kind: "null" }
  | { kind: "bool"; value: boolean }
  | { kind: "number"; text: string }
  | { kind: "string"; value: string }
  | { kind: "array"; items: JsonValue[] }
  | { kind: "object"; members: Map<string, JsonValue> };

class ParseError extends Error {}

function parseJson(input: string): JsonValue {
  let pos = 0;
  const n = input.length;

  function isWs(c: string): boolean {
    return c === " " || c === "\t" || c === "\r" || c === "\n";
  }

  function skipWs(): void {
    while (pos < n && isWs(input[pos])) pos++;
  }

  function peek(): string {
    if (pos >= n) throw new ParseError("eof");
    return input[pos];
  }

  function parseValue(): JsonValue {
    skipWs();
    const c = peek();
    if (c === "{") return parseObject();
    if (c === "[") return parseArray();
    if (c === '"') return { kind: "string", value: parseString() };
    if (c === "t") {
      expectWord("true");
      return { kind: "bool", value: true };
    }
    if (c === "f") {
      expectWord("false");
      return { kind: "bool", value: false };
    }
    if (c === "n") {
      expectWord("null");
      return { kind: "null" };
    }
    if (c === "-" || (c >= "0" && c <= "9")) return parseNumber();
    throw new ParseError("unexpected");
  }

  function expectWord(w: string): void {
    if (input.slice(pos, pos + w.length) !== w) throw new ParseError("word");
    pos += w.length;
  }

  function parseNumber(): JsonValue {
    const start = pos;
    if (input[pos] === "-") pos++;
    // int part
    if (pos >= n) throw new ParseError("num");
    const d = input[pos];
    if (d === "0") {
      pos++;
    } else if (d >= "1" && d <= "9") {
      pos++;
      while (pos < n && input[pos] >= "0" && input[pos] <= "9") pos++;
    } else {
      throw new ParseError("num");
    }
    // frac
    if (pos < n && input[pos] === ".") {
      pos++;
      if (pos >= n || !(input[pos] >= "0" && input[pos] <= "9"))
        throw new ParseError("num");
      while (pos < n && input[pos] >= "0" && input[pos] <= "9") pos++;
    }
    // exp
    if (pos < n && (input[pos] === "e" || input[pos] === "E")) {
      pos++;
      if (pos < n && (input[pos] === "+" || input[pos] === "-")) pos++;
      if (pos >= n || !(input[pos] >= "0" && input[pos] <= "9"))
        throw new ParseError("num");
      while (pos < n && input[pos] >= "0" && input[pos] <= "9") pos++;
    }
    return { kind: "number", text: input.slice(start, pos) };
  }

  function parseString(): string {
    // input[pos] === '"'
    pos++;
    let out = "";
    while (true) {
      if (pos >= n) throw new ParseError("str");
      const c = input[pos];
      if (c === '"') {
        pos++;
        return out;
      }
      if (c === "\\") {
        pos++;
        if (pos >= n) throw new ParseError("str");
        const e = input[pos];
        pos++;
        switch (e) {
          case '"':
            out += '"';
            break;
          case "\\":
            out += "\\";
            break;
          case "/":
            out += "/";
            break;
          case "b":
            out += "\b";
            break;
          case "f":
            out += "\f";
            break;
          case "n":
            out += "\n";
            break;
          case "r":
            out += "\r";
            break;
          case "t":
            out += "\t";
            break;
          case "u": {
            if (pos + 4 > n) throw new ParseError("str");
            const hex = input.slice(pos, pos + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) throw new ParseError("str");
            pos += 4;
            out += String.fromCharCode(parseInt(hex, 16));
            break;
          }
          default:
            throw new ParseError("str");
        }
      } else {
        const code = c.charCodeAt(0);
        if (code < 0x20) throw new ParseError("str");
        out += c;
        pos++;
      }
    }
  }

  function parseArray(): JsonValue {
    pos++; // [
    const items: JsonValue[] = [];
    skipWs();
    if (pos < n && input[pos] === "]") {
      pos++;
      return { kind: "array", items };
    }
    while (true) {
      items.push(parseValue());
      skipWs();
      if (pos >= n) throw new ParseError("arr");
      const c = input[pos];
      if (c === ",") {
        pos++;
        continue;
      }
      if (c === "]") {
        pos++;
        return { kind: "array", items };
      }
      throw new ParseError("arr");
    }
  }

  function parseObject(): JsonValue {
    pos++; // {
    const members = new Map<string, JsonValue>();
    skipWs();
    if (pos < n && input[pos] === "}") {
      pos++;
      return { kind: "object", members };
    }
    while (true) {
      skipWs();
      if (pos >= n || input[pos] !== '"') throw new ParseError("obj");
      const key = parseString();
      skipWs();
      if (pos >= n || input[pos] !== ":") throw new ParseError("obj");
      pos++;
      const val = parseValue();
      members.set(key, val);
      skipWs();
      if (pos >= n) throw new ParseError("obj");
      const c = input[pos];
      if (c === ",") {
        pos++;
        continue;
      }
      if (c === "}") {
        pos++;
        return { kind: "object", members };
      }
      throw new ParseError("obj");
    }
  }

  const v = parseValue();
  skipWs();
  if (pos !== n) throw new ParseError("trailing");
  return v;
}

function encodeString(s: string): string {
  let out = '"';
  for (let i = 0; i < s.length; i++) {
    const code = s.charCodeAt(i);
    const ch = s[i];
    if (ch === '"') out += '\\"';
    else if (ch === "\\") out += "\\\\";
    else if (ch === "\n") out += "\\n";
    else if (ch === "\t") out += "\\t";
    else if (ch === "\r") out += "\\r";
    else if (code < 0x20) {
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
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (v.kind) {
    case "null":
      return "null";
    case "bool":
      return v.value ? "true" : "false";
    case "number":
      return v.text;
    case "string":
      return encodeString(v.value);
    case "array": {
      if (v.items.length === 0) return "[]";
      const parts = v.items.map((it) => padInner + format(it, indent + 1));
      return "[\n" + parts.join(",\n") + "\n" + pad + "]";
    }
    case "object": {
      if (v.members.size === 0) return "{}";
      const keys = Array.from(v.members.keys()).sort();
      const parts = keys.map(
        (k) => padInner + encodeString(k) + ": " + format(v.members.get(k)!, indent + 1)
      );
      return "{\n" + parts.join(",\n") + "\n" + pad + "}";
    }
  }
}

function main(): void {
  let data: Buffer;
  try {
    data = fs.readFileSync(0);
  } catch {
    process.stdout.write("ERR\n");
    return;
  }
  let text: string;
  try {
    text = data.toString("utf8");
  } catch {
    process.stdout.write("ERR\n");
    return;
  }
  // Strip BOM if present
  if (text.charCodeAt(0) === 0xfeff) text = text.slice(1);
  let value: JsonValue;
  try {
    value = parseJson(text);
  } catch {
    process.stdout.write("ERR\n");
    return;
  }
  process.stdout.write(format(value, 0) + "\n");
}

main();

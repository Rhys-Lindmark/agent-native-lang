// Canonical JSON formatter

type JsonValue =
  | { kind: "object"; entries: Map<string, JsonValue> }
  | { kind: "array"; items: JsonValue[] }
  | { kind: "string"; value: string }
  | { kind: "number"; raw: string }
  | { kind: "bool"; value: boolean }
  | { kind: "null" };

class ParseError extends Error {}

function parseJson(input: string): JsonValue {
  let pos = 0;
  const len = input.length;

  function skipWs(): void {
    while (pos < len) {
      const c = input.charCodeAt(pos);
      if (c === 0x20 || c === 0x09 || c === 0x0a || c === 0x0d) {
        pos++;
      } else {
        break;
      }
    }
  }

  function peek(): string {
    return pos < len ? input[pos] : "";
  }

  function parseValue(): JsonValue {
    skipWs();
    if (pos >= len) throw new ParseError("unexpected end");
    const c = input[pos];
    if (c === "{") return parseObject();
    if (c === "[") return parseArray();
    if (c === '"') return { kind: "string", value: parseString() };
    if (c === "t") return parseLiteral("true", { kind: "bool", value: true });
    if (c === "f") return parseLiteral("false", { kind: "bool", value: false });
    if (c === "n") return parseLiteral("null", { kind: "null" });
    if (c === "-" || (c >= "0" && c <= "9")) return parseNumber();
    throw new ParseError("unexpected char");
  }

  function parseLiteral(lit: string, val: JsonValue): JsonValue {
    if (input.slice(pos, pos + lit.length) !== lit) {
      throw new ParseError("bad literal");
    }
    pos += lit.length;
    return val;
  }

  function parseObject(): JsonValue {
    pos++; // {
    const entries = new Map<string, JsonValue>();
    skipWs();
    if (peek() === "}") {
      pos++;
      return { kind: "object", entries };
    }
    while (true) {
      skipWs();
      if (peek() !== '"') throw new ParseError("expected key");
      const key = parseString();
      skipWs();
      if (peek() !== ":") throw new ParseError("expected colon");
      pos++;
      const val = parseValue();
      entries.set(key, val);
      skipWs();
      const c = peek();
      if (c === ",") {
        pos++;
        continue;
      }
      if (c === "}") {
        pos++;
        return { kind: "object", entries };
      }
      throw new ParseError("expected , or }");
    }
  }

  function parseArray(): JsonValue {
    pos++; // [
    const items: JsonValue[] = [];
    skipWs();
    if (peek() === "]") {
      pos++;
      return { kind: "array", items };
    }
    while (true) {
      items.push(parseValue());
      skipWs();
      const c = peek();
      if (c === ",") {
        pos++;
        continue;
      }
      if (c === "]") {
        pos++;
        return { kind: "array", items };
      }
      throw new ParseError("expected , or ]");
    }
  }

  function parseString(): string {
    pos++; // opening quote
    let result = "";
    while (true) {
      if (pos >= len) throw new ParseError("unterminated string");
      const c = input.charCodeAt(pos);
      if (c === 0x22) {
        pos++;
        return result;
      }
      if (c === 0x5c) {
        pos++;
        if (pos >= len) throw new ParseError("unterminated escape");
        const e = input[pos];
        pos++;
        switch (e) {
          case '"': result += '"'; break;
          case "\\": result += "\\"; break;
          case "/": result += "/"; break;
          case "b": result += "\b"; break;
          case "f": result += "\f"; break;
          case "n": result += "\n"; break;
          case "r": result += "\r"; break;
          case "t": result += "\t"; break;
          case "u": {
            if (pos + 4 > len) throw new ParseError("bad unicode escape");
            const hex = input.slice(pos, pos + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hex)) {
              throw new ParseError("bad unicode escape");
            }
            result += String.fromCharCode(parseInt(hex, 16));
            pos += 4;
            break;
          }
          default:
            throw new ParseError("unknown escape");
        }
      } else if (c < 0x20) {
        throw new ParseError("raw control char");
      } else {
        result += input[pos];
        pos++;
      }
    }
  }

  function parseNumber(): JsonValue {
    const start = pos;
    if (pos < len && input[pos] === "-") pos++;
    if (pos >= len) throw new ParseError("bad number");
    if (input[pos] === "0") {
      pos++;
    } else if (input[pos] >= "1" && input[pos] <= "9") {
      while (pos < len && input[pos] >= "0" && input[pos] <= "9") pos++;
    } else {
      throw new ParseError("bad number");
    }
    if (pos < len && input[pos] === ".") {
      pos++;
      if (pos >= len || input[pos] < "0" || input[pos] > "9") {
        throw new ParseError("bad fraction");
      }
      while (pos < len && input[pos] >= "0" && input[pos] <= "9") pos++;
    }
    if (pos < len && (input[pos] === "e" || input[pos] === "E")) {
      pos++;
      if (pos < len && (input[pos] === "+" || input[pos] === "-")) pos++;
      if (pos >= len || input[pos] < "0" || input[pos] > "9") {
        throw new ParseError("bad exponent");
      }
      while (pos < len && input[pos] >= "0" && input[pos] <= "9") pos++;
    }
    return { kind: "number", raw: input.slice(start, pos) };
  }

  skipWs();
  const val = parseValue();
  skipWs();
  if (pos !== len) throw new ParseError("trailing garbage");
  return val;
}

function encodeString(s: string): string {
  let out = '"';
  let i = 0;
  while (i < s.length) {
    const code = s.charCodeAt(i);
    if (code === 0x22) {
      out += '\\"';
      i++;
    } else if (code === 0x5c) {
      out += "\\\\";
      i++;
    } else if (code === 0x0a) {
      out += "\\n";
      i++;
    } else if (code === 0x09) {
      out += "\\t";
      i++;
    } else if (code === 0x0d) {
      out += "\\r";
      i++;
    } else if (code < 0x20) {
      out += "\\u" + code.toString(16).padStart(4, "0");
      i++;
    } else if (code >= 0xd800 && code <= 0xdbff) {
      // high surrogate
      if (i + 1 < s.length) {
        const next = s.charCodeAt(i + 1);
        if (next >= 0xdc00 && next <= 0xdfff) {
          // valid pair
          out += s[i] + s[i + 1];
          i += 2;
          continue;
        }
      }
      out += "\\u" + code.toString(16).padStart(4, "0");
      i++;
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      // lone low surrogate
      out += "\\u" + code.toString(16).padStart(4, "0");
      i++;
    } else {
      out += s[i];
      i++;
    }
  }
  out += '"';
  return out;
}

function format(val: JsonValue, indent: number): string {
  const pad = "  ".repeat(indent);
  const padInner = "  ".repeat(indent + 1);
  switch (val.kind) {
    case "null":
      return "null";
    case "bool":
      return val.value ? "true" : "false";
    case "number":
      return val.raw;
    case "string":
      return encodeString(val.value);
    case "array": {
      if (val.items.length === 0) return "[]";
      const parts = val.items.map((item) => padInner + format(item, indent + 1));
      return "[\n" + parts.join(",\n") + "\n" + pad + "]";
    }
    case "object": {
      if (val.entries.size === 0) return "{}";
      const keys = Array.from(val.entries.keys()).sort();
      const parts = keys.map(
        (k) =>
          padInner +
          encodeString(k) +
          ": " +
          format(val.entries.get(k)!, indent + 1),
      );
      return "{\n" + parts.join(",\n") + "\n" + pad + "}";
    }
  }
}

async function main(): Promise<void> {
  const decoder = new TextDecoder("utf-8", { fatal: true });
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  const total = chunks.reduce((a, c) => a + c.length, 0);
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
  let value: JsonValue;
  try {
    value = parseJson(input);
  } catch {
    console.log("ERR");
    return;
  }
  console.log(format(value, 0));
}

await main();

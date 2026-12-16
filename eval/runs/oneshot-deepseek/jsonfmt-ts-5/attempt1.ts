const HEX = "0123456789abcdef";

class ParseError extends Error {}

function parseJSON(s: string): unknown {
  let i = 0;
  const n = s.length;
  function ws() {
    while (i < n) {
      const c = s[i];
      if (c === " " || c === "\t" || c === "\r" || c === "\n") i++;
      else break;
    }
  }
  function parseValue(): unknown {
    ws();
    if (i >= n) throw new ParseError();
    const c = s[i];
    if (c === "{") return parseObject();
    if (c === "[") return parseArray();
    if (c === '"') return parseString();
    if (c === "t") { expect("true"); return true; }
    if (c === "f") { expect("false"); return false; }
    if (c === "n") { expect("null"); return null; }
    if (c === "-" || (c >= "0" && c <= "9")) return parseNumber();
    throw new ParseError();
  }
  function expect(word: string) {
    if (s.startsWith(word, i)) i += word.length;
    else throw new ParseError();
  }
  function parseObject(): unknown {
    i++; // {
    const obj: Record<string, unknown> = {};
    ws();
    if (i < n && s[i] === "}") { i++; return obj; }
    for (;;) {
      ws();
      if (i >= n || s[i] !== '"') throw new ParseError();
      const key = parseString();
      ws();
      if (i >= n || s[i] !== ":") throw new ParseError();
      i++;
      const val = parseValue();
      obj[key] = val;
      ws();
      if (i >= n) throw new ParseError();
      if (s[i] === ",") { i++; continue; }
      if (s[i] === "}") { i++; return obj; }
      throw new ParseError();
    }
  }
  function parseArray(): unknown {
    i++; // [
    const arr: unknown[] = [];
    ws();
    if (i < n && s[i] === "]") { i++; return arr; }
    for (;;) {
      arr.push(parseValue());
      ws();
      if (i >= n) throw new ParseError();
      if (s[i] === ",") { i++; continue; }
      if (s[i] === "]") { i++; return arr; }
      throw new ParseError();
    }
  }
  function parseString(): string {
    i++; // opening quote
    let out = "";
    for (;;) {
      if (i >= n) throw new ParseError();
      const c = s[i];
      if (c === '"') { i++; return out; }
      if (c === "\\") {
        i++;
        if (i >= n) throw new ParseError();
        const e = s[i];
        if (e === '"') { out += '"'; i++; }
        else if (e === "\\") { out += "\\"; i++; }
        else if (e === "/") { out += "/"; i++; }
        else if (e === "b") { out += "\b"; i++; }
        else if (e === "f") { out += "\f"; i++; }
        else if (e === "n") { out += "\n"; i++; }
        else if (e === "r") { out += "\r"; i++; }
        else if (e === "t") { out += "\t"; i++; }
        else if (e === "u") {
          i++;
          if (i + 4 > n) throw new ParseError();
          let code = 0;
          for (let k = 0; k < 4; k++) {
            const h = s[i + k];
            const d = HEX.indexOf(h);
            if (d < 0) throw new ParseError();
            code = code * 16 + d;
          }
          i += 4;
          out += String.fromCharCode(code);
        } else throw new ParseError();
      } else {
        const cc = c.charCodeAt(0);
        if (cc < 0x20) throw new ParseError();
        out += c;
        i++;
      }
    }
  }
  function parseNumber(): string {
    const start = i;
    if (s[i] === "-") i++;
    if (i >= n) throw new ParseError();
    if (s[i] === "0") {
      i++;
    } else if (s[i] >= "1" && s[i] <= "9") {
      i++;
      while (i < n && s[i] >= "0" && s[i] <= "9") i++;
    } else throw new ParseError();
    if (i < n && s[i] === ".") {
      i++;
      if (i >= n || s[i] < "0" || s[i] > "9") throw new ParseError();
      while (i < n && s[i] >= "0" && s[i] <= "9") i++;
    }
    if (i < n && (s[i] === "e" || s[i] === "E")) {
      i++;
      if (i < n && (s[i] === "+" || s[i] === "-")) i++;
      if (i >= n || s[i] < "0" || s[i] > "9") throw new ParseError();
      while (i < n && s[i] >= "0" && s[i] <= "9") i++;
    }
    return s.slice(start, i);
  }
  const v = parseValue();
  ws();
  if (i !== n) throw new ParseError();
  return v;
}

function encodeString(str: string): string {
  let out = '"';
  for (let k = 0; k < str.length; k++) {
    const c = str[k];
    const code = c.charCodeAt(0);
    if (c === '"') out += '\\"';
    else if (c === "\\") out += "\\\\";
    else if (c === "\n") out += "\\n";
    else if (c === "\t") out += "\\t";
    else if (c === "\r") out += "\\r";
    else if (code < 0x20) out += "\\u" + code.toString(16).padStart(4, "0");
    else if (code >= 0xd800 && code <= 0xdbff) {
      const next = k + 1 < str.length ? str.charCodeAt(k + 1) : 0;
      if (next >= 0xdc00 && next <= 0xdfff) {
        out += c + str[k + 1];
        k++;
      } else {
        out += "\\u" + code.toString(16).padStart(4, "0");
      }
    } else if (code >= 0xdc00 && code <= 0xdfff) {
      out += "\\u" + code.toString(16).padStart(4, "0");
    } else out += c;
  }
  return out + '"';
}

function format(v: unknown, indent: number): string {
  const pad = "  ".repeat(indent);
  if (v === null) return "null";
  if (v === true) return "true";
  if (v === false) return "false";
  if (typeof v === "string") return encodeString(v);
  if (typeof v === "number") return (v as unknown as { raw: string }).raw ?? String(v);
  if (Array.isArray(v)) {
    if (v.length === 0) return "[]";
    const childPad = "  ".repeat(indent + 1);
    const parts = v.map((e) => childPad + format(e, indent + 1));
    return "[\n" + parts.join(",\n") + "\n" + pad + "]";
  }
  const obj = v as Record<string, unknown>;
  const keys = Object.keys(obj);
  if (keys.length === 0) return "{}";
  keys.sort();
  const childPad = "  ".repeat(indent + 1);
  const parts = keys.map(
    (k) => childPad + encodeString(k) + ": " + format(obj[k], indent + 1)
  );
  return "{\n" + parts.join(",\n") + "\n" + pad + "}";
}

// Keep raw number text by wrapping parsed numbers
function wrapNumbers(v: unknown): unknown {
  if (typeof v === "string" || v === null || typeof v === "boolean") return v;
  if (Array.isArray(v)) return v.map(wrapNumbers);
  if (typeof v === "number") return v; // shouldn't happen
  const obj = v as Record<string, unknown>;
  const out: Record<string, unknown> = {};
  for (const k of Object.keys(obj)) out[k] = wrapNumbers(obj[k]);
  return out;
}

function main() {
  const input = Deno.readTextFileSync("/dev/stdin");
  try {
    const parsed = parseJSON(input);
    // Re-parse numbers to preserve raw text: we need raw text per number token.
    // Instead of wrapping, re-walk the input. Simpler: modify parser to store raw.
    const out = formatWithRaw(parsed);
    Deno.stdout.writeSync(new TextEncoder().encode(out + "\n"));
  } catch (e) {
    if (e instanceof ParseError) {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    } else {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
    }
  }
}

// Since parseNumber returns raw string but parseValue returns unknown, we need
// a representation that carries raw text. Use a wrapper class for numbers.
class RawNumber {
  raw: string;
  constructor(raw: string) { this.raw = raw; }
}

function parseJSONWithRaw(s: string): unknown {
  // reuse parseJSON but numbers become RawNumber. We'll inline a variant.
  let i = 0;
  const n = s.length;
  function ws() {
    while (i < n) {
      const c = s[i];
      if (c === " " || c === "\t" || c === "\r" || c === "\n") i++;
      else break;
    }
  }
  function parseValue(): unknown {
    ws();
    if (i >= n) throw new ParseError();
    const c = s[i];
    if (c === "{") return parseObject();
    if (c === "[") return parseArray();
    if (c === '"') return parseString();
    if (c === "t") { expect("true"); return true; }
    if (c === "f") { expect("false"); return false; }
    if (c === "n") { expect("null"); return null; }
    if (c === "-" || (c >= "0" && c <= "9")) return new RawNumber(parseNumber());
    throw new ParseError();
  }
  function expect(word: string) {
    if (s.startsWith(word, i)) i += word.length;
    else throw new ParseError();
  }
  function parseObject(): unknown {
    i++;
    const obj: Record<string, unknown> = {};
    ws();
    if (i < n && s[i] === "}") { i++; return obj; }
    for (;;) {
      ws();
      if (i >= n || s[i] !== '"') throw new ParseError();
      const key = parseString();
      ws();
      if (i >= n || s[i] !== ":") throw new ParseError();
      i++;
      const val = parseValue();
      obj[key] = val;
      ws();
      if (i >= n) throw new ParseError();
      if (s[i] === ",") { i++; continue; }
      if (s[i] === "}") { i++; return obj; }
      throw new ParseError();
    }
  }
  function parseArray(): unknown {
    i++;
    const arr: unknown[] = [];
    ws();
    if (i < n && s[i] === "]") { i++; return arr; }
    for (;;) {
      arr.push(parseValue());
      ws();
      if (i >= n) throw new ParseError();
      if (s[i] === ",") { i++; continue; }
      if (s[i] === "]") { i++; return arr; }
      throw new ParseError();
    }
  }
  function parseString(): string {
    i++;
    let out = "";
    for (;;) {
      if (i >= n) throw new ParseError();
      const c = s[i];
      if (c === '"') { i++; return out; }
      if (c === "\\") {
        i++;
        if (i >= n) throw new ParseError();
        const e = s[i];
        if (e === '"') { out += '"'; i++; }
        else if (e === "\\") { out += "\\"; i++; }
        else if (e === "/") { out += "/"; i++; }
        else if (e === "b") { out += "\b"; i++; }
        else if (e === "f") { out += "\f"; i++; }
        else if (e === "n") { out += "\n"; i++; }
        else if (e === "r") { out += "\r"; i++; }
        else if (e === "t") { out += "\t"; i++; }
        else if (e === "u") {
          i++;
          if (i + 4 > n) throw new ParseError();
          let code = 0;
          for (let k = 0; k < 4; k++) {
            const h = s[i + k];
            const d = HEX.indexOf(h);
            if (d < 0) throw new ParseError();
            code = code * 16 + d;
          }
          i += 4;
          out += String.fromCharCode(code);
        } else throw new ParseError();
      } else {
        const cc = c.charCodeAt(0);
        if (cc < 0x20) throw new ParseError();
        out += c;
        i++;
      }
    }
  }
  function parseNumber(): string {
    const start = i;
    if (s[i] === "-") i++;
    if (i >= n) throw new ParseError();
    if (s[i] === "0") {
      i++;
    } else if (s[i] >= "1" && s[i] <= "9") {
      i++;
      while (i < n && s[i] >= "0" && s[i] <= "9") i++;
    } else throw new ParseError();
    if (i < n && s[i] === ".") {
      i++;
      if (i >= n || s[i] < "0" || s[i] > "9") throw new ParseError();
      while (i < n && s[i] >= "0" && s[i] <= "9") i++;
    }
    if (i < n && (s[i] === "e" || s[i] === "E")) {
      i++;
      if (i < n && (s[i] === "+" || s[i] === "-")) i++;
      if (i >= n || s[i] < "0" || s[i] > "9") throw new ParseError();
      while (i < n && s[i] >= "0" && s[i] <= "9") i++;
    }
    return s.slice(start, i);
  }
  const v = parseValue();
  ws();
  if (i !== n) throw new ParseError();
  return v;
}

function formatWithRaw(v: unknown, indent: number): string {
  const pad = "  ".repeat(indent);
  if (v === null) return "null";
  if (v === true) return "true";
  if (v === false) return "false";
  if (v instanceof RawNumber) return v.raw;
  if (typeof v === "string") return encodeString(v);
  if (Array.isArray(v)) {
    if (v.length === 0) return "[]";
    const childPad = "  ".repeat(indent + 1);
    const parts = v.map((e) => childPad + formatWithRaw(e, indent + 1));
    return "[\n" + parts.join(",\n") + "\n" + pad + "]";
  }
  const obj = v as Record<string, unknown>;
  const keys = Object.keys(obj);
  if (keys.length === 0) return "{}";
  keys.sort();
  const childPad = "  ".repeat(indent + 1);
  const parts = keys.map(
    (k) => childPad + encodeString(k) + ": " + formatWithRaw(obj[k], indent + 1)
  );
  return "{\n" + parts.join(",\n") + "\n" + pad + "}";
}

function main2() {
  const input = Deno.readTextFileSync("/dev/stdin");
  try {
    const parsed = parseJSONWithRaw(input);
    const out = formatWithRaw(parsed, 0);
    Deno.stdout.writeSync(new TextEncoder().encode(out + "\n"));
  } catch {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR\n"));
  }
}

main2();

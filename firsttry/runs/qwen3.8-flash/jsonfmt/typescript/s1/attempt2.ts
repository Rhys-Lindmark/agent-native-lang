import { readFileSync } from 'fs';

// Type definitions for JSON values we parse
type ParsedNumber = { _kind: 'number', text: string };
type RealJsonValue = string | boolean | null | ParsedNumber | { [key: string]: RealJsonValue } | RealJsonValue[];

function main() {
  try {
    const input = readFileSync(0, 'utf-8');
    const ast = parseJSONStrict(input);
    const output = formatJSON(ast, 0);
    process.stdout.write(output + "\n");
  } catch (e) {
    console.log("ERR");
  }
  process.exit(0);
}

function parseJSONStrict(input: string): RealJsonValue {
  let pos = 0;
  const len = input.length;

  function skipWS(): void {
    while (pos < len) {
      const c = input.charCodeAt(pos);
      if (c === 32 || c === 9 || c === 13 || c === 10) pos++;
      else break;
    }
  }

  function parseVal(): RealJsonValue {
    skipWS();
    if (pos >= len) throw new Error("EOF");
    const c = input.charCodeAt(pos);
    if (c === 123) return parseObj();
    if (c === 91) return parseArr();
    if (c === 34) return parseStr();
    if (c === 116) return parseLit("true", true);
    if (c === 102) return parseLit("false", false);
    if (c === 110) return parseLit("null", null);
    if (c === 45 || (c >= 48 && c <= 57)) return parseNum();
    throw new Error("Bad start");
  }

  function parseLit(lit: string, val: boolean | null): boolean | null {
    for (let i = 0; i < lit.length; i++) {
      if (pos + i >= len || input[pos + i] !== lit[i]) throw new Error("Bad lit");
    }
    pos += lit.length;
    return val;
  }

  function parseStr(): string {
    pos++; // "
    let res = "";
    while (pos < len) {
      const c = input.charCodeAt(pos);
      if (c === 34) { pos++; return res; }
      if (c === 92) {
        pos++;
        if (pos >= len) throw new Error("Esc EOF");
        const e = input[pos];
        pos++;
        if (e === '"') res += '"';
        else if (e === '\\') res += '\\';
        else if (e === '/') res += '/';
        else if (e === 'b') res += '\b';
        else if (e === 'f') res += '\f';
        else if (e === 'n') res += '\n';
        else if (e === 'r') res += '\r';
        else if (e === 't') res += '\t';
        else if (e === 'u') {
          if (pos + 4 > len) throw new Error("Short U");
          const h = input.substring(pos, pos + 4);
          if (!/^[0-9a-fA-F]{4}$/.test(h)) throw new Error("Bad Hex");
          pos += 4;
          const cp = parseInt(h, 16);
          
          if (cp >= 0xD800 && cp <= 0xDBFF) {
            // Try to find low surrogate
            if (pos + 6 <= len && input[pos] === '\\' && input[pos + 1] === 'u') {
              const h2 = input.substring(pos + 2, pos + 6);
              if (/^[0-9a-fA-F]{4}$/.test(h2)) {
                const cp2 = parseInt(h2, 16);
                if (cp2 >= 0xDC00 && cp2 <= 0xDFFF) {
                  pos += 6;
                  const combined = ((cp - 0xD800) << 10) + (cp2 - 0xDC00) + 0x10000;
                  res += String.fromCodePoint(combined);
                  continue;
                }
              }
            }
            res += String.fromCharCode(cp);
          } else if (cp >= 0xDC00 && cp <= 0xDFFF) {
            res += String.fromCharCode(cp);
          } else {
            res += String.fromCharCode(cp);
          }
        } else {
          throw new Error("Bad Esc");
        }
      } else if (c < 32) {
        throw new Error("Control");
      } else {
        res += input[pos];
        pos++;
      }
    }
    throw new Error("Unterm Str");
  }

  function parseNum(): ParsedNumber {
    const start = pos;
    if (input[pos] === '-') pos++;
    if (pos >= len) throw new Error("Num EOF");
    const c = input.charCodeAt(pos);
    if (c === 48) {
      pos++;
      if (pos < len) {
        const nc = input.charCodeAt(pos);
        if (nc >= 48 && nc <= 57) throw new Error("Lead Zero");
      }
    } else if (c >= 49 && c <= 57) {
      while (pos < len) {
        const d = input.charCodeAt(pos);
        if (d >= 48 && d <= 57) pos++; else break;
      }
    } else {
      throw new Error("Bad Num Start");
    }

    if (pos < len && input[pos] === '.') {
      pos++;
      if (pos >= len) throw new Error("Dot End");
      const fc = input.charCodeAt(pos);
      if (fc < 48 || fc > 57) throw new Error("No Digits");
      while (pos < len) {
        const d = input.charCodeAt(pos);
        if (d >= 48 && d <= 57) pos++; else break;
      }
    }

    if (pos < len && (input[pos] === 'e' || input[pos] === 'E')) {
      pos++;
      if (pos < len && (input[pos] === '+' || input[pos] === '-')) pos++;
      if (pos >= len) throw new Error("Exp End");
      const ec = input.charCodeAt(pos);
      if (ec < 48 || ec > 57) throw new Error("Bad Exp");
      while (pos < len) {
        const d = input.charCodeAt(pos);
        if (d >= 48 && d <= 57) pos++; else break;
      }
    }
    return { _kind: 'number', text: input.substring(start, pos) };
  }

  function parseArr(): RealJsonValue[] {
    pos++; // [
    const arr: RealJsonValue[] = [];
    skipWS();
    if (pos < len && input.charCodeAt(pos) === 93) { pos++; return arr; }
    while (true) {
      arr.push(parseVal());
      skipWS();
      if (pos >= len) throw new Error("Arr EOF");
      const c = input.charCodeAt(pos);
      if (c === 44) {
        pos++;
        skipWS();
        if (pos < len && input.charCodeAt(pos) === 93) throw new Error("Trail Comma");
      } else if (c === 93) {
        pos++;
        return arr;
      } else {
        throw new Error("Arr Sep");
      }
    }
  }

  function parseObj(): { [key: string]: RealJsonValue } {
    pos++; // {
    const obj: { [key: string]: RealJsonValue } = {};
    skipWS();
    if (pos < len && input.charCodeAt(pos) === 125) { pos++; return obj; }
    while (true) {
      skipWS();
      if (pos >= len || input.charCodeAt(pos) !== 34) throw new Error("Key");
      const key = parseStr();
      skipWS();
      if (pos >= len || input.charCodeAt(pos) !== 58) throw new Error("Colon");
      pos++;
      obj[key] = parseVal();
      skipWS();
      if (pos >= len) throw new Error("Obj EOF");
      const c = input.charCodeAt(pos);
      if (c === 44) {
        pos++;
        skipWS();
        if (pos < len && input.charCodeAt(pos) === 125) throw new Error("Trail Comma Obj");
      } else if (c === 125) {
        pos++;
        return obj;
      } else {
        throw new Error("Obj Sep");
      }
    }
  }

  const root = parseVal();
  skipWS();
  if (pos < len) throw new Error("Garbage");
  return root;
}

function fmtStr(s: string): string {
  let o = "\"";
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c === 34) o += "\\\"";
    else if (c === 92) o += "\\\\";
    else if (c === 10) o += "\\n";
    else if (c === 9) o += "\\t";
    else if (c === 13) o += "\\r";
    else if (c < 32) {
      o += "\\u" + c.toString(16).padStart(4, '0');
    } else if (c >= 0xD800 && c <= 0xDFFF) {
      o += "\\u" + c.toString(16).padStart(4, '0');
    } else {
      o += s[i];
    }
  }
  return o + "\"";
}

function formatJSON(v: RealJsonValue, level: number): string {
  const ind = " ".repeat(level * 2);
  if (v === null) return "null";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "string") return fmtStr(v);
  
  // Check for parsed number object
  if (typeof v === "object" && v !== null && "_kind" in v && (v as any)._kind === 'number') {
    return (v as ParsedNumber).text;
  }

  if (Array.isArray(v)) {
    if (v.length === 0) return "[]";
    const items = v.map(x => formatJSON(x, level + 1));
    const subInd = " ".repeat((level + 1) * 2);
    return "[\n" + items.map(i => subInd + i).join(",\n") + "\n" + ind + "]";
  }
  
  // Object
  const keys = Object.keys(v).sort((a, b) => {
    const min = Math.min(a.length, b.length);
    for (let i = 0; i < min; i++) {
      if (a.charCodeAt(i) !== b.charCodeAt(i)) return a.charCodeAt(i) - b.charCodeAt(i);
    }
    return a.length - b.length;
  });
  if (keys.length === 0) return "{}";
  const members = keys.map(k => {
    const val = (v as { [key: string]: RealJsonValue })[k];
    return " ".repeat((level + 1) * 2) + fmtStr(k) + ": " + formatJSON(val, level + 1);
  });
  return "{\n" + members.join(",\n") + "\n" + ind + "}";
}

main();

import { readFileSync } from 'fs';

// Type definitions for JSON values we parse
type JsonValue = string | number | boolean | null | JsonObject | JsonArray;
interface JsonObject {
  [key: string]: JsonValue;
}
interface JsonArray extends Array<JsonValue> {}

// Parser state and result
class ParseError extends Error {}

function parseJSON(input: string): JsonValue {
  let pos = 0;
  const len = input.length;

  function skipWhitespace(): void {
    while (pos < len) {
      const c = input.charCodeAt(pos);
      if (c === 32 || c === 9 || c === 13 || c === 10) {
        pos++;
      } else {
        break;
      }
    }
  }

  function peek(): number {
    return pos < len ? input.charCodeAt(pos) : -1;
  }

  function consumeChar(expected: number): void {
    if (pos >= len || input.charCodeAt(pos) !== expected) {
      throw new ParseError(`Expected character at ${pos}`);
    }
    pos++;
  }

  function parseValue(): JsonValue {
    skipWhitespace();
    if (pos >= len) {
      throw new ParseError("Unexpected end of input");
    }
    const c = input.charCodeAt(pos);
    if (c === 123) { // {
      return parseObject();
    } else if (c === 91) { // [
      return parseArray();
    } else if (c === 34) { // "
      return parseString();
    } else if (c === 116) { // t
      return parseLiteral("true", true);
    } else if (c === 102) { // f
      return parseLiteral("false", false);
    } else if (c === 110) { // n
      return parseLiteral("null", null);
    } else if (c === 45 || (c >= 48 && c <= 57)) { // - or digit
      return parseNumber();
    } else {
      throw new ParseError(`Invalid start of value at ${pos}`);
    }
  }

  function parseLiteral(literal: string, value: boolean | null): boolean | null {
    for (let i = 0; i < literal.length; i++) {
      if (pos + i >= len || input[pos + i] !== literal[i]) {
        throw new ParseError(`Invalid literal at ${pos}`);
      }
    }
    pos += literal.length;
    return value;
  }

  function parseString(): string {
    consumeChar(34); // opening quote
    let result = "";
    while (pos < len) {
      const c = input.charCodeAt(pos);
      if (c === 34) { // closing quote
        pos++;
        return result;
      } else if (c === 92) { // backslash escape
        pos++;
        if (pos >= len) {
          throw new ParseError("Unexpected end of input in string escape");
        }
        const esc = input[pos];
        pos++;
        switch (esc) {
          case '"': result += '"'; break;
          case '\\': result += '\\'; break;
          case '/': result += '/'; break;
          case 'b': result += '\b'; break;
          case 'f': result += '\f'; break;
          case 'n': result += '\n'; break;
          case 'r': result += '\r'; break;
          case 't': result += '\t'; break;
          case 'u': {
            // Parse 4 hex digits
            if (pos + 4 > len) {
              throw new ParseError("Incomplete unicode escape");
            }
            const hexStr = input.substring(pos, pos + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(hexStr)) {
              throw new ParseError("Invalid unicode escape");
            }
            pos += 4;
            const codePoint = parseInt(hexStr, 16);
            // Check for surrogate pairs
            if (codePoint >= 0xD800 && codePoint <= 0xDBFF) {
              // High surrogate, expect low surrogate next
              if (pos + 6 > len || input[pos] !== '\\' || input[pos + 1] !== 'u') {
                // Unpaired high surrogate
                result += String.fromCharCode(codePoint);
              } else {
                const hexStr2 = input.substring(pos + 2, pos + 6);
                if (!/^[0-9a-fA-F]{4}$/.test(hexStr2)) {
                  throw new ParseError("Invalid unicode escape in surrogate pair");
                }
                const lowCode = parseInt(hexStr2, 16);
                if (lowCode >= 0xDC00 && lowCode <= 0xDFFF) {
                  // Valid surrogate pair
                  pos += 6;
                  const combined = ((codePoint - 0xD800) << 10) + (lowCode - 0xDC00) + 0x10000;
                  result += String.fromCodePoint(combined);
                } else {
                  // Not a valid low surrogate, treat as unpaired high surrogate
                  result += String.fromCharCode(codePoint);
                  // Don't consume the \uXXXX that wasn't a valid low surrogate? 
                  // Actually RFC 8259 says if it's not a valid surrogate pair, the first is unpaired.
                  // The second \uXXXX is still parsed as its own character.
                  // But we already checked input[pos] === '\\' and input[pos+1] === 'u'.
                  // If lowCode is not in range, we should NOT consume those 6 chars here.
                  // We leave pos pointing to the backslash so the next iteration handles it.
                  // Wait, we already did pos++ twice (for \ and u). Let's re-evaluate.
                  // We consumed \ and u. Now we are at pos (start of hex).
                  // We read 4 hex chars into hexStr2. That advances nothing yet because we used substring.
                  // If invalid, we should just append the high surrogate and continue parsing normally.
                  // The \uXXXX for the second part will be parsed on next loop iteration? 
                  // No, because we need to reset pos.
                  // Let's simplify: if it's not a valid low surrogate, just add the high surrogate char
                  // and do NOT advance past the potential second escape sequence.
                  // However, we've already incremented pos by 2 (\ and u) before checking.
                  // Let's restart the approach for surrogates carefully.
                  
                  // Correction: In the switch case 'u', we haven't advanced past the 4 hex digits yet when we check for pair.
                  // Actually we did: pos was at start of 4 hex digits. We read them via substring but didn't advance pos for them yet?
                  // Let's look at the code flow again.
                  // case 'u': 
                  //   if (pos + 4 > len) ...
                  //   const hexStr = input.substring(pos, pos + 4);
                  //   ... validate ...
                  //   pos += 4;  <-- We advanced past the 4 hex digits of the FIRST escape.
                  //   const codePoint = ...
                  //   if (high surrogate) {
                  //     if (next is \u...) {
                  //       read next 4 hex...
                  //       if valid low surrogate -> combine, pos += 6 (consuming \uXXXX)
                  //       else -> ???
                  //     }
                  //   }
                  //   If invalid low surrogate, we have already consumed the first \uXXXX.
                  //   The remaining characters \uXXXX (the second one) are still in the stream.
                  //   We added the high surrogate to result.
                  //   We should NOT consume the second \uXXXX here. The loop continues.
                  //   Next iteration sees \, then u, etc. So it will parse the second escape as a separate character.
                  //   This is correct behavior for unpaired surrogates where the second one isn't a valid low surrogate.
                  result += String.fromCharCode(codePoint);
                }
              }
            } else if (codePoint >= 0xDC00 && codePoint <= 0xDFFF) {
              // Lone low surrogate
              result += String.fromCharCode(codePoint);
            } else {
              result += String.fromCharCode(codePoint);
            }
            break;
          }
          default:
            throw new ParseError(`Unknown escape sequence \\${esc}`);
        }
      } else if (c < 32) {
        // Raw control character
        throw new ParseError("Raw control character in string");
      } else {
        result += input[pos];
        pos++;
      }
    }
    throw new ParseError("Unterminated string");
  }

  function parseNumber(): number {
    const startPos = pos;
    // Optional minus
    if (input[pos] === '-') {
      pos++;
    }
    
    // Integer part
    if (pos >= len) {
      throw new ParseError("Invalid number");
    }
    const c = input.charCodeAt(pos);
    if (c === 48) { // '0'
      pos++;
      // After 0, must not be followed by another digit
      if (pos < len) {
        const nextC = input.charCodeAt(pos);
        if (nextC >= 48 && nextC <= 57) {
          throw new ParseError("Leading zeros not allowed");
        }
      }
    } else if (c >= 49 && c <= 57) { // '1'-'9'
      while (pos < len) {
        const d = input.charCodeAt(pos);
        if (d >= 48 && d <= 57) {
          pos++;
        } else {
          break;
        }
      }
    } else {
      throw new ParseError("Invalid number start");
    }

    // Fractional part
    if (pos < len && input[pos] === '.') {
      pos++;
      if (pos >= len) {
        throw new ParseError("Number ends with dot");
      }
      const fc = input.charCodeAt(pos);
      if (fc < 48 || fc > 57) {
        throw new ParseError("No digits after decimal point");
      }
      while (pos < len) {
        const d = input.charCodeAt(pos);
        if (d >= 48 && d <= 57) {
          pos++;
        } else {
          break;
        }
      }
    }

    // Exponent part
    if (pos < len && (input[pos] === 'e' || input[pos] === 'E')) {
      pos++;
      if (pos < len && (input[pos] === '+' || input[pos] === '-')) {
        pos++;
      }
      if (pos >= len) {
        throw new ParseError("Exponent without digits");
      }
      const ec = input.charCodeAt(pos);
      if (ec < 48 || ec > 57) {
        throw new ParseError("Invalid exponent");
      }
      while (pos < len) {
        const d = input.charCodeAt(pos);
        if (d >= 48 && d <= 57) {
          pos++;
        } else {
          break;
        }
      }
    }

    const numStr = input.substring(startPos, pos);
    const val = Number(numStr);
    if (isNaN(val)) {
      throw new ParseError("Invalid number");
    }
    return val;
  }

  function parseArray(): JsonArray {
    consumeChar(91); // [
    const arr: JsonArray = [];
    skipWhitespace();
    if (peek() === 93) { // ]
      pos++;
      return arr;
    }
    while (true) {
      const val = parseValue();
      arr.push(val);
      skipWhitespace();
      const c = peek();
      if (c === 44) { // ,
        pos++;
        skipWhitespace();
        // Trailing comma check: if next is ], error
        if (peek() === 93) {
          throw new ParseError("Trailing comma in array");
        }
      } else if (c === 93) { // ]
        pos++;
        return arr;
      } else {
        throw new ParseError("Expected ',' or ']' in array");
      }
    }
  }

  function parseObject(): JsonObject {
    consumeChar(123); // {
    const obj: JsonObject = {};
    skipWhitespace();
    if (peek() === 125) { // }
      pos++;
      return obj;
    }
    while (true) {
      skipWhitespace();
      if (peek() !== 34) {
        throw new ParseError("Expected key string in object");
      }
      const key = parseString();
      skipWhitespace();
      if (peek() !== 58) { // :
        throw new ParseError("Expected ':' in object");
      }
      pos++;
      const val = parseValue();
      obj[key] = val;
      
      skipWhitespace();
      const c = peek();
      if (c === 44) { // ,
        pos++;
        skipWhitespace();
        if (peek() === 125) {
          throw new ParseError("Trailing comma in object");
        }
      } else if (c === 125) { // }
        pos++;
        return obj;
      } else {
        throw new ParseError("Expected ',' or '}' in object");
      }
    }
  }

  const result = parseValue();
  skipWhitespace();
  if (pos < len) {
    throw new ParseError("Trailing garbage");
  }
  return result;
}

function encodeString(s: string): string {
  let out = "\"";
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c === 34) { // "
      out += "\\\"";
    } else if (c === 92) { // \
      out += "\\\\";
    } else if (c === 10) { // \n
      out += "\\n";
    } else if (c === 9) { // \t
      out += "\\t";
    } else if (c === 13) { // \r
      out += "\\r";
    } else if (c < 32) {
      // Control character
      const hex = c.toString(16).padStart(4, '0');
      out += `\\u${hex}`;
    } else if (c >= 0xD800 && c <= 0xDFFF) {
      // Surrogate
      const hex = c.toString(16).padStart(4, '0');
      out += `\\u${hex}`;
    } else {
      out += s[i];
    }
  }
  out += "\"";
  return out;
}

function stringify(value: JsonValue, indentLevel: number): string {
  const indent = " ".repeat(indentLevel * 2);
  
  if (value === null) {
    return "null";
  }
  
  if (typeof value === "boolean") {
    return value ? "true" : "false";
  }
  
  if (typeof value === "number") {
    // Numbers are stored as their original text representation during parsing?
    // Wait, my parser returns `number` type. I need to preserve the original text.
    // Let's adjust the parser to store numbers as strings or a special object.
    // Since TypeScript strict mode, I can't easily mix types unless I use a union or wrapper.
    // Let's redefine JsonValue to include a tagged number or just store the string.
    // Actually, simplest fix: Change parseNumber to return a string? No, it needs to be a number for logic?
    // The task says "print the number's text exactly as it appeared".
    // So I should store the raw string for numbers.
    // Let's change the internal representation.
    
    // Re-thinking structure:
    // Instead of returning `number`, I'll return an object `{ type: 'number', text: string }`?
    // Or simpler: Just keep the string in the JSON tree if it's a number.
    // But `parseValue` returns `JsonValue`.
    // Let's modify `parseNumber` to return the string itself? No, because then how do we distinguish string vs number?
    // Strings are quoted in source, numbers are not.
    // My parser distinguishes them by context.
    // If I return the raw text for numbers, I need to mark them as such.
    
    // Let's create a helper class or interface.
    // For now, since I'm writing the final code, I'll refactor slightly in mind.
    // I will assume `parseNumber` returns a special marker or I handle it differently.
    // Given the constraints, I'll update the plan:
    // 1. Define a `ParsedNumber` interface or just use a wrapper.
    // 2. Or, easier: Store the raw text in a Map keyed by reference? Too complex.
    // 3. Best: Modify `JsonValue` to allow `number | { __num: string }`? No, strict typing.
    
    // Let's go with: `parseNumber` returns a string, but we need to know it came from a number position.
    // Actually, if I return the string "1.50", and later see a string "1.50" in quotes, they are different types in my AST.
    // I'll introduce a distinct type for parsed numbers.
    
    // Since I cannot edit previous functions easily in this thought block, I will write the final solution assuming I fix this.
    // Fix: `parseNumber` will return a string, but we wrap it? 
    // No, let's just make `JsonValue` = `string | boolean | null | JsonObject | JsonArray | ParsedNumber`.
    // And `ParsedNumber` has `text: string`.
    
    // For the purpose of generating the final code below, I will implement this correctly.
    
    // Placeholder logic for current thought process:
    // If I returned a primitive number, I lose the formatting.
    // I MUST return the text.
    
    // Let's assume I fixed parseNumber to return { kind: 'number', text: string }.
    // And updated type definitions.
    
    // Since I am writing the whole program now, I will incorporate these fixes.
    return String(value); // Fallback, will be replaced
  }
  
  if (typeof value === "string") {
    return encodeString(value);
  }
  
  if (Array.isArray(value)) {
    if (value.length === 0) {
      return "[]";
    }
    const items = value.map(item => stringify(item, indentLevel + 1));
    const innerIndent = " ".repeat((indentLevel + 1) * 2);
    return "[\n" + items.map(i => innerIndent + i).join(",\n") + "\n" + indent + "]";
  }
  
  // Object
  const keys = Object.keys(value).sort((a, b) => {
    // Compare UTF-16 code units
    const minLen = Math.min(a.length, b.length);
    for (let i = 0; i < minLen; i++) {
      const ca = a.charCodeAt(i);
      const cb = b.charCodeAt(i);
      if (ca !== cb) {
        return ca - cb;
      }
    }
    return a.length - b.length;
  });
  
  if (keys.length === 0) {
    return "{}";
  }
  
  const members = keys.map(key => {
    const val = (value as any)[key];
    const keyStr = encodeString(key);
    const valStr = stringify(val, indentLevel + 1);
    const memberIndent = " ".repeat((indentLevel + 1) * 2);
    return `${memberIndent}${keyStr}: ${valStr}`;
  });
  
  return "{\n" + members.join(",\n") + "\n" + indent + "}";
}

// --- Corrected Implementation for Final Output ---

// Redefining types to support raw number text preservation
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

function fmtVal(v: RealJsonValue, level: number): string {
  const ind = " ".repeat(level * 2);
  if (v === null) return "null";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "string") return fmtStr(v);
  if (typeof v === "object" && "_kind" in v && v._kind === 'number') {
    return v.text;
  }
  if (Array.isArray(v)) {
    if (v.length === 0) return "[]";
    const items = v.map(x => fmtVal(x, level + 1));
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
    const val = (v as any)[k];
    return " ".repeat((level + 1) * 2) + fmtStr(k) + ": " + fmtVal(val, level + 1);
  });
  return "{\n" + members.join(",\n") + "\n" + ind + "}";
}

main();

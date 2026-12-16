// Integer expression evaluator
// Reads lines from stdin, evaluates integer arithmetic expressions.

type Token =
  | { kind: "num"; value: bigint }
  | { kind: "op"; value: string }
  | { kind: "lparen" }
  | { kind: "rparen" };

function tokenize(input: string): Token[] | null {
  const tokens: Token[] = [];
  let i = 0;
  const n = input.length;
  while (i < n) {
    const c = input[i];
    if (c === " " || c === "\t" || c === "\r") {
      i++;
      continue;
    }
    if (c >= "0" && c <= "9") {
      let j = i;
      while (j < n && input[j] >= "0" && input[j] <= "9") j++;
      tokens.push({ kind: "num", value: BigInt(input.slice(i, j)) });
      i = j;
      continue;
    }
    if (c === "+" || c === "-" || c === "*" || c === "/" || c === "%") {
      tokens.push({ kind: "op", value: c });
      i++;
      continue;
    }
    if (c === "(") {
      tokens.push({ kind: "lparen" });
      i++;
      continue;
    }
    if (c === ")") {
      tokens.push({ kind: "rparen" });
      i++;
      continue;
    }
    return null; // invalid character
  }
  return tokens;
}

class ParseError extends Error {}
class DivZeroError extends Error {}

class Parser {
  tokens: Token[];
  pos: number;
  constructor(tokens: Token[]) {
    this.tokens = tokens;
    this.pos = 0;
  }
  peek(): Token | undefined {
    return this.tokens[this.pos];
  }
  next(): Token | undefined {
    return this.tokens[this.pos++];
  }
  parseExpr(): bigint {
    let value = this.parseTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        this.next();
        const rhs = this.parseTerm();
        value = t.value === "+" ? value + rhs : value - rhs;
      } else {
        break;
      }
    }
    return value;
  }
  parseTerm(): bigint {
    let value = this.parseUnary();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        this.next();
        const rhs = this.parseUnary();
        if (t.value === "*") {
          value = value * rhs;
        } else if (t.value === "/") {
          if (rhs === 0n) throw new DivZeroError();
          value = value / rhs; // BigInt division truncates toward zero
        } else {
          if (rhs === 0n) throw new DivZeroError();
          value = value % rhs; // BigInt remainder has sign of left operand
        }
      } else {
        break;
      }
    }
    return value;
  }
  parseUnary(): bigint {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.next();
      return -this.parseUnary();
    }
    return this.parseAtom();
  }
  parseAtom(): bigint {
    const t = this.next();
    if (!t) throw new ParseError();
    if (t.kind === "num") return t.value;
    if (t.kind === "lparen") {
      const value = this.parseExpr();
      const close = this.next();
      if (!close || close.kind !== "rparen") throw new ParseError();
      return value;
    }
    throw new ParseError();
  }
}

function checkSyntax(tokens: Token[]): boolean {
  // Walk the grammar without evaluating, to validate syntax.
  let pos = 0;
  const peek = () => tokens[pos];
  const next = () => tokens[pos++];

  function parseExpr(): void {
    parseTerm();
    while (true) {
      const t = peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        next();
        parseTerm();
      } else break;
    }
  }
  function parseTerm(): void {
    parseUnary();
    while (true) {
      const t = peek();
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        next();
        parseUnary();
      } else break;
    }
  }
  function parseUnary(): void {
    const t = peek();
    if (t && t.kind === "op" && t.value === "-") {
      next();
      parseUnary();
      return;
    }
    parseAtom();
  }
  function parseAtom(): void {
    const t = next();
    if (!t) throw new ParseError();
    if (t.kind === "num") return;
    if (t.kind === "lparen") {
      parseExpr();
      const close = next();
      if (!close || close.kind !== "rparen") throw new ParseError();
      return;
    }
    throw new ParseError();
  }

  try {
    parseExpr();
    if (pos !== tokens.length) return false;
  } catch (e) {
    if (e instanceof ParseError) return false;
    throw e;
  }
  return true;
}

function evaluateLine(line: string): string {
  const tokens = tokenize(line);
  if (tokens === null) return "ERR parse";
  if (tokens.length === 0) return "ERR parse";
  if (!checkSyntax(tokens)) return "ERR parse";
  const parser = new Parser(tokens);
  try {
    const value = parser.parseExpr();
    return value.toString();
  } catch (e) {
    if (e instanceof DivZeroError) return "ERR div0";
    if (e instanceof ParseError) return "ERR parse";
    throw e;
  }
}

async function main() {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  let buffer = "";
  const out: string[] = [];
  const readChunk = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(readChunk);
    if (n === null) break;
    buffer += decoder.decode(readChunk.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = buffer.indexOf("\n")) >= 0) {
      const line = buffer.slice(0, idx);
      buffer = buffer.slice(idx + 1);
      if (line.trim() === "") continue;
      out.push(evaluateLine(line));
    }
  }
  buffer += decoder.decode();
  if (buffer.trim() !== "") {
    out.push(evaluateLine(buffer));
  }
  if (out.length > 0) {
    await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
  }
}

await main();

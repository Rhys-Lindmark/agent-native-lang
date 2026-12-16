import { readAll } from "https://deno.land/std/io/read_all.ts";

class ParseError extends Error {}
class DivZeroError extends Error {}

type Token =
  | { kind: "num"; value: bigint }
  | { kind: "op"; value: string }
  | { kind: "lparen" }
  | { kind: "rparen" };

function tokenize(s: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === " " || c === "\t" || c === "\r") {
      i++;
      continue;
    }
    if (c >= "0" && c <= "9") {
      let j = i;
      while (j < s.length && s[j] >= "0" && s[j] <= "9") j++;
      tokens.push({ kind: "num", value: BigInt(s.slice(i, j)) });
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
    throw new ParseError();
  }
  return tokens;
}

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

  parseExpr(): void {
    this.parseTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        this.pos++;
        this.parseTerm();
      } else {
        break;
      }
    }
  }

  parseTerm(): void {
    this.parseUnary();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        this.pos++;
        this.parseUnary();
      } else {
        break;
      }
    }
  }

  parseUnary(): void {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.pos++;
      this.parseUnary();
      return;
    }
    this.parseAtom();
  }

  parseAtom(): void {
    const t = this.peek();
    if (!t) throw new ParseError();
    if (t.kind === "num") {
      this.pos++;
      return;
    }
    if (t.kind === "lparen") {
      this.pos++;
      this.parseExpr();
      const r = this.peek();
      if (!r || r.kind !== "rparen") throw new ParseError();
      this.pos++;
      return;
    }
    throw new ParseError();
  }
}

function checkSyntax(tokens: Token[]): void {
  const p = new Parser(tokens);
  p.parseExpr();
  if (p.pos !== tokens.length) throw new ParseError();
}

function truncDiv(a: bigint, b: bigint): bigint {
  const q = a / b; // BigInt division truncates toward zero
  return q;
}

function truncMod(a: bigint, b: bigint): bigint {
  return a - truncDiv(a, b) * b;
}

class Evaluator {
  tokens: Token[];
  pos: number;

  constructor(tokens: Token[]) {
    this.tokens = tokens;
    this.pos = 0;
  }

  peek(): Token | undefined {
    return this.tokens[this.pos];
  }

  evalExpr(): bigint {
    let acc = this.evalTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        this.pos++;
        const rhs = this.evalTerm();
        if (t.value === "+") acc = acc + rhs;
        else acc = acc - rhs;
      } else {
        break;
      }
    }
    return acc;
  }

  evalTerm(): bigint {
    let acc = this.evalUnary();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        this.pos++;
        const rhs = this.evalUnary();
        if (t.value === "*") {
          acc = acc * rhs;
        } else if (t.value === "/") {
          if (rhs === 0n) throw new DivZeroError();
          acc = truncDiv(acc, rhs);
        } else {
          if (rhs === 0n) throw new DivZeroError();
          acc = truncMod(acc, rhs);
        }
      } else {
        break;
      }
    }
    return acc;
  }

  evalUnary(): bigint {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.pos++;
      return -this.evalUnary();
    }
    return this.evalAtom();
  }

  evalAtom(): bigint {
    const t = this.peek();
    if (!t) throw new ParseError();
    if (t.kind === "num") {
      this.pos++;
      return t.value;
    }
    if (t.kind === "lparen") {
      this.pos++;
      const v = this.evalExpr();
      const r = this.peek();
      if (!r || r.kind !== "rparen") throw new ParseError();
      this.pos++;
      return v;
    }
    throw new ParseError();
  }
}

function evaluate(tokens: Token[]): bigint {
  const e = new Evaluator(tokens);
  const v = e.evalExpr();
  if (e.pos !== tokens.length) throw new ParseError();
  return v;
}

async function main(): Promise<void> {
  const buf = await readAll(Deno.stdin);
  const text = new TextDecoder().decode(buf);
  const lines = text.split("\n");
  const out: string[] = [];
  for (const line of lines) {
    if (line.trim() === "") continue;
    try {
      const tokens = tokenize(line);
      checkSyntax(tokens);
      const value = evaluate(tokens);
      out.push(value.toString());
    } catch (e) {
      if (e instanceof ParseError) {
        out.push("ERR parse");
      } else if (e instanceof DivZeroError) {
        out.push("ERR div0");
      } else {
        throw e;
      }
    }
  }
  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

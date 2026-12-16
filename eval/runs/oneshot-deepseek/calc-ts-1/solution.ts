// Integer expression evaluator
// Grammar:
//   expr   := term (('+' | '-') term)*
//   term   := unary (('*' | '/' | '%') unary)*
//   unary  := '-' unary | atom
//   atom   := non-negative decimal integer | '(' expr ')'

type Token =
  | { kind: "num"; value: bigint }
  | { kind: "op"; value: "+" | "-" | "*" | "/" | "%" }
  | { kind: "lparen" }
  | { kind: "rparen" };

class ParseError extends Error {}
class DivZeroError extends Error {}

function tokenize(line: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  const n = line.length;
  while (i < n) {
    const c = line[i];
    if (c === " " || c === "\t" || c === "\r") {
      i++;
      continue;
    }
    if (c >= "0" && c <= "9") {
      let j = i;
      while (j < n && line[j] >= "0" && line[j] <= "9") j++;
      tokens.push({ kind: "num", value: BigInt(line.slice(i, j)) });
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
    throw new ParseError("bad char");
  }
  return tokens;
}

class Parser {
  private tokens: Token[];
  private pos: number;
  constructor(tokens: Token[]) {
    this.tokens = tokens;
    this.pos = 0;
  }

  peek(): Token | undefined {
    return this.tokens[this.pos];
  }

  next(): Token | undefined {
    const t = this.tokens[this.pos];
    if (t !== undefined) this.pos++;
    return t;
  }

  expectEnd(): void {
    if (this.pos !== this.tokens.length) throw new ParseError("trailing");
  }

  parseExpr(): bigint {
    let left = this.parseTerm();
    for (;;) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        this.next();
        const right = this.parseTerm();
        left = t.value === "+" ? left + right : left - right;
      } else {
        break;
      }
    }
    return left;
  }

  parseTerm(): bigint {
    let left = this.parseUnary();
    for (;;) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        this.next();
        const right = this.parseUnary();
        if (t.value === "*") {
          left = left * right;
        } else if (t.value === "/") {
          if (right === 0n) throw new DivZeroError();
          left = left / right; // BigInt division truncates toward zero
        } else {
          if (right === 0n) throw new DivZeroError();
          left = left % right; // BigInt remainder has sign of left operand
        }
      } else {
        break;
      }
    }
    return left;
  }

  parseUnary(): bigint {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.next();
      const v = this.parseUnary();
      return -v;
    }
    return this.parseAtom();
  }

  parseAtom(): bigint {
    const t = this.next();
    if (t === undefined) throw new ParseError("unexpected end");
    if (t.kind === "num") return t.value;
    if (t.kind === "lparen") {
      const v = this.parseExpr();
      const r = this.next();
      if (!r || r.kind !== "rparen") throw new ParseError("expected )");
      return v;
    }
    throw new ParseError("unexpected token");
  }
}

function evaluateLine(line: string): string {
  let tokens: Token[];
  try {
    tokens = tokenize(line);
  } catch {
    return "ERR parse";
  }
  if (tokens.length === 0) {
    // Should not happen since blank lines are filtered out.
    return "ERR parse";
  }
  const parser = new Parser(tokens);
  let value: bigint;
  try {
    value = parser.parseExpr();
    parser.expectEnd();
  } catch (e) {
    if (e instanceof DivZeroError) return "ERR div0";
    return "ERR parse";
  }
  return value.toString();
}

async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let pending = "";
  const out: string[] = [];

  const processLine = (line: string): void => {
    // Strip trailing \r if present.
    let s = line;
    if (s.endsWith("\r")) s = s.slice(0, -1);
    // Check blank line: only spaces/tabs
    let blank = true;
    for (let i = 0; i < s.length; i++) {
      const c = s[i];
      if (c !== " " && c !== "\t") {
        blank = false;
        break;
      }
    }
    if (blank) return;
    out.push(evaluateLine(s));
  };

  for (;;) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) >= 0) {
      const line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      processLine(line);
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    processLine(pending);
  }

  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

if (import.meta.main) {
  await main();
}

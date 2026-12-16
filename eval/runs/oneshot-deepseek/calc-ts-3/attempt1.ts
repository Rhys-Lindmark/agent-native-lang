// Read all of stdin
const input = await new Response(Deno.stdin.readable).text();
const lines = input.split("\n");

// Token types
type Token =
  | { kind: "num"; text: string }
  | { kind: "op"; text: "+" | "-" | "*" | "/" | "%" }
  | { kind: "lparen" }
  | { kind: "rparen" };

// Tokenize a line; returns null on invalid character
function tokenize(line: string): Token[] | null {
  const tokens: Token[] = [];
  let i = 0;
  while (i < line.length) {
    const c = line[i];
    if (c === " " || c === "\t" || c === "\r") {
      i++;
      continue;
    }
    if (c >= "0" && c <= "9") {
      let j = i;
      while (j < line.length && line[j] >= "0" && line[j] <= "9") j++;
      tokens.push({ kind: "num", text: line.slice(i, j) });
      i = j;
      continue;
    }
    if (c === "+" || c === "-" || c === "*" || c === "/" || c === "%") {
      tokens.push({ kind: "op", text: c });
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
    return null;
  }
  return tokens;
}

// AST node types
type Node =
  | { kind: "num"; value: bigint }
  | { kind: "neg"; operand: Node }
  | { kind: "bin"; op: "+" | "-" | "*" | "/" | "%"; left: Node; right: Node };

// Parser (recursive descent) over token array
class ParseError extends Error {}
class Parser {
  tokens: Token[];
  pos: number;
  constructor(tokens: Token[]) {
    this.tokens = tokens;
    this.pos = 0;
  }
  peek(): Token | null {
    return this.pos < this.tokens.length ? this.tokens[this.pos] : null;
  }
  next(): Token | null {
    const t = this.peek();
    if (t) this.pos++;
    return t;
  }
  parseExpr(): Node {
    let left = this.parseTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.text === "+" || t.text === "-")) {
        this.next();
        const right = this.parseTerm();
        left = { kind: "bin", op: t.text, left, right };
      } else {
        break;
      }
    }
    return left;
  }
  parseTerm(): Node {
    let left = this.parseUnary();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.text === "*" || t.text === "/" || t.text === "%")) {
        this.next();
        const right = this.parseUnary();
        left = { kind: "bin", op: t.text, left, right };
      } else {
        break;
      }
    }
    return left;
  }
  parseUnary(): Node {
    const t = this.peek();
    if (t && t.kind === "op" && t.text === "-") {
      this.next();
      const operand = this.parseUnary();
      return { kind: "neg", operand };
    }
    return this.parseAtom();
  }
  parseAtom(): Node {
    const t = this.next();
    if (!t) throw new ParseError("unexpected end");
    if (t.kind === "num") {
      return { kind: "num", value: BigInt(t.text) };
    }
    if (t.kind === "lparen") {
      const inner = this.parseExpr();
      const close = this.next();
      if (!close || close.kind !== "rparen") throw new ParseError("expected )");
      return inner;
    }
    throw new ParseError("unexpected token");
  }
}

// Evaluation with div-by-zero detection
class DivZero extends Error {}
function evaluate(node: Node): bigint {
  switch (node.kind) {
    case "num":
      return node.value;
    case "neg":
      return -evaluate(node.operand);
    case "bin": {
      const a = evaluate(node.left);
      const b = evaluate(node.right);
      switch (node.op) {
        case "+":
          return a + b;
        case "-":
          return a - b;
        case "*":
          return a * b;
        case "/": {
          if (b === 0n) throw new DivZero();
          // Truncate toward zero
          return a / b;
        }
        case "%": {
          if (b === 0n) throw new DivZero();
          // Remainder with sign of left operand (BigInt % already does this)
          return a % b;
        }
      }
    }
  }
}

const out: string[] = [];
for (const rawLine of lines) {
  const line = rawLine;
  // Ignore blank lines (only whitespace)
  if (line.trim() === "") continue;

  const tokens = tokenize(line);
  if (tokens === null) {
    out.push("ERR parse");
    continue;
  }

  // Parse fully; check no trailing tokens
  let ast: Node;
  try {
    const parser = new Parser(tokens);
    ast = parser.parseExpr();
    if (parser.pos !== tokens.length) {
      throw new ParseError("trailing tokens");
    }
  } catch (e) {
    if (e instanceof ParseError) {
      out.push("ERR parse");
      continue;
    }
    throw e;
  }

  // Evaluate
  try {
    const result = evaluate(ast);
    out.push(result.toString());
  } catch (e) {
    if (e instanceof DivZero) {
      out.push("ERR div0");
    } else {
      throw e;
    }
  }
}

console.log(out.join("\n"));

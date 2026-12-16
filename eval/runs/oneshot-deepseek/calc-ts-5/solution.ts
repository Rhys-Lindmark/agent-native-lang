// BigInt-based expression evaluator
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
    return null;
  }
  return tokens;
}

class ParseError extends Error {}

class Parser {
  tokens: Token[];
  pos: number = 0;

  constructor(tokens: Token[]) {
    this.tokens = tokens;
  }

  peek(): Token | undefined {
    return this.tokens[this.pos];
  }

  next(): Token {
    const t = this.tokens[this.pos];
    if (!t) throw new ParseError("unexpected end");
    this.pos++;
    return t;
  }

  // Parse into an AST for validation first, then evaluate.
  parseExpr(): Node {
    let left = this.parseTerm();
    for (;;) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        this.next();
        const right = this.parseTerm();
        left = { kind: "binop", op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  parseTerm(): Node {
    let left = this.parseUnary();
    for (;;) {
      const t = this.peek();
      if (
        t &&
        t.kind === "op" &&
        (t.value === "*" || t.value === "/" || t.value === "%")
      ) {
        this.next();
        const right = this.parseUnary();
        left = { kind: "binop", op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  parseUnary(): Node {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.next();
      const operand = this.parseUnary();
      return { kind: "neg", operand };
    }
    return this.parseAtom();
  }

  parseAtom(): Node {
    const t = this.peek();
    if (!t) throw new ParseError("unexpected end");
    if (t.kind === "num") {
      this.next();
      return { kind: "num", value: t.value };
    }
    if (t.kind === "lparen") {
      this.next();
      const e = this.parseExpr();
      const close = this.peek();
      if (!close || close.kind !== "rparen") {
        throw new ParseError("expected )");
      }
      this.next();
      return e;
    }
    throw new ParseError("unexpected token");
  }
}

type Node =
  | { kind: "num"; value: bigint }
  | { kind: "neg"; operand: Node }
  | {
      kind: "binop";
      op: "+" | "-" | "*" | "/" | "%";
      left: Node;
      right: Node;
    };

class DivByZero extends Error {}

function truncDiv(a: bigint, b: bigint): bigint {
  // BigInt division already truncates toward zero in JS/TS.
  return a / b;
}

function truncMod(a: bigint, b: bigint): bigint {
  // Remainder with sign of left operand: a - (a/b)*b
  return a - truncDiv(a, b) * b;
}

function evalNode(node: Node): bigint {
  switch (node.kind) {
    case "num":
      return node.value;
    case "neg":
      return -evalNode(node.operand);
    case "binop": {
      const l = evalNode(node.left);
      const r = evalNode(node.right);
      switch (node.op) {
        case "+":
          return l + r;
        case "-":
          return l - r;
        case "*":
          return l * r;
        case "/":
          if (r === 0n) throw new DivByZero();
          return truncDiv(l, r);
        case "%":
          if (r === 0n) throw new DivByZero();
          return truncMod(l, r);
      }
    }
  }
}

function evaluateLine(line: string): string {
  const tokens = tokenize(line);
  if (tokens === null) return "ERR parse";
  if (tokens.length === 0) return "ERR parse";
  const parser = new Parser(tokens);
  let ast: Node;
  try {
    ast = parser.parseExpr();
    if (parser.pos !== tokens.length) return "ERR parse";
  } catch (e) {
    if (e instanceof ParseError) return "ERR parse";
    throw e;
  }
  try {
    return evalNode(ast).toString();
  } catch (e) {
    if (e instanceof DivByZero) return "ERR div0";
    throw e;
  }
}

async function readAllStdin(): Promise<string> {
  const decoder = new TextDecoder();
  let result = "";
  const buf = new Uint8Array(4096);
  for (;;) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    result += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  result += decoder.decode();
  return result;
}

async function main() {
  const input = await readAllStdin();
  const lines = input.split("\n");
  const out: string[] = [];
  for (const rawLine of lines) {
    const line = rawLine.replace(/\r$/, "");
    if (line.trim() === "") continue;
    out.push(evaluateLine(line));
  }
  if (out.length > 0) {
    await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
  }
}

await main();

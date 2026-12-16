// eval.ts
// Deno 2, strict mode. Run: deno check eval.ts && deno run eval.ts

type Token =
  | { kind: "num"; value: bigint }
  | { kind: "op"; value: string }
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
    if (c === " " || c === "\t" || c === "\r" || c === "\n" || c === "\v" || c === "\f") {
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
    throw new ParseError(`unexpected character: ${c}`);
  }
  return tokens;
}

// Parser produces an AST.
type Node =
  | { type: "num"; value: bigint }
  | { type: "neg"; operand: Node }
  | { type: "bin"; op: string; left: Node; right: Node };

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

  parseExpr(): Node {
    let left = this.parseTerm();
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
        this.pos++;
        const right = this.parseTerm();
        left = { type: "bin", op: t.value, left, right };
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
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
        this.pos++;
        const right = this.parseUnary();
        left = { type: "bin", op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }

  parseUnary(): Node {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.pos++;
      const operand = this.parseUnary();
      return { type: "neg", operand };
    }
    return this.parseAtom();
  }

  parseAtom(): Node {
    const t = this.peek();
    if (!t) throw new ParseError("unexpected end of input");
    if (t.kind === "num") {
      this.pos++;
      return { type: "num", value: t.value };
    }
    if (t.kind === "lparen") {
      this.pos++;
      const inner = this.parseExpr();
      const close = this.peek();
      if (!close || close.kind !== "rparen") throw new ParseError("expected ')'");
      this.pos++;
      return inner;
    }
    throw new ParseError("unexpected token");
  }

  parseFull(): Node {
    const node = this.parseExpr();
    if (this.pos !== this.tokens.length) throw new ParseError("trailing tokens");
    return node;
  }
}

function truncDiv(a: bigint, b: bigint): bigint {
  // Truncate toward zero.
  const q = a / b;
  return q;
}

function truncMod(a: bigint, b: bigint): bigint {
  // Remainder with sign of left operand.
  return a - truncDiv(a, b) * b;
}

function evaluate(node: Node): bigint {
  switch (node.type) {
    case "num":
      return node.value;
    case "neg":
      return -evaluate(node.operand);
    case "bin": {
      const l = evaluate(node.left);
      const r = evaluate(node.right);
      switch (node.op) {
        case "+":
          return l + r;
        case "-":
          return l - r;
        case "*":
          return l * r;
        case "/":
          if (r === 0n) throw new DivZeroError();
          return truncDiv(l, r);
        case "%":
          if (r === 0n) throw new DivZeroError();
          return truncMod(l, r);
        default:
          throw new ParseError("unknown op");
      }
    }
  }
}

function processLine(line: string): string {
  try {
    const tokens = tokenize(line);
    if (tokens.length === 0) return ""; // shouldn't happen (blanks filtered)
    const parser = new Parser(tokens);
    const ast = parser.parseFull();
    const value = evaluate(ast);
    return value.toString();
  } catch (e) {
    if (e instanceof ParseError) return "ERR parse";
    if (e instanceof DivZeroError) return "ERR div0";
    throw e;
  }
}

async function main() {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let pending = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) >= 0) {
      const line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      const trimmed = line.trim();
      if (trimmed.length === 0) continue;
      out.push(processLine(trimmed));
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    const trimmed = pending.trim();
    if (trimmed.length > 0) out.push(processLine(trimmed));
  }

  const encoder = new TextEncoder();
  const joined = out.map((s) => s + "\n").join("");
  await Deno.stdout.write(encoder.encode(joined));
}

if (import.meta.main) {
  await main();
}

// Read all stdin
const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
const buf = new Uint8Array(4096);
while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  chunks.push(buf.slice(0, n));
}
let totalLen = 0;
for (const c of chunks) totalLen += c.length;
const all = new Uint8Array(totalLen);
let off = 0;
for (const c of chunks) {
  all.set(c, off);
  off += c.length;
}
const input = decoder.decode(all);

// Tokenizer
type Token =
  | { type: "num"; value: bigint }
  | { type: "op"; value: "+" | "-" | "*" | "/" | "%" }
  | { type: "lparen" }
  | { type: "rparen" };

function tokenize(s: string): Token[] | null {
  const tokens: Token[] = [];
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === " " || c === "\t") {
      i++;
      continue;
    }
    if (c >= "0" && c <= "9") {
      let j = i;
      while (j < s.length && s[j] >= "0" && s[j] <= "9") j++;
      tokens.push({ type: "num", value: BigInt(s.slice(i, j)) });
      i = j;
      continue;
    }
    if (c === "+" || c === "-" || c === "*" || c === "/" || c === "%") {
      tokens.push({ type: "op", value: c });
      i++;
      continue;
    }
    if (c === "(") {
      tokens.push({ type: "lparen" });
      i++;
      continue;
    }
    if (c === ")") {
      tokens.push({ type: "rparen" });
      i++;
      continue;
    }
    return null;
  }
  return tokens;
}

// Parser producing an AST
type Node =
  | { kind: "num"; value: bigint }
  | { kind: "neg"; operand: Node }
  | { kind: "bin"; op: "+" | "-" | "*" | "/" | "%"; left: Node; right: Node };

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
  parseExpr(): Node | null {
    let left = this.parseTerm();
    if (left === null) return null;
    while (true) {
      const t = this.peek();
      if (t && t.type === "op" && (t.value === "+" || t.value === "-")) {
        this.pos++;
        const right = this.parseTerm();
        if (right === null) return null;
        left = { kind: "bin", op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }
  parseTerm(): Node | null {
    let left = this.parseUnary();
    if (left === null) return null;
    while (true) {
      const t = this.peek();
      if (
        t && t.type === "op" &&
        (t.value === "*" || t.value === "/" || t.value === "%")
      ) {
        this.pos++;
        const right = this.parseUnary();
        if (right === null) return null;
        left = { kind: "bin", op: t.value, left, right };
      } else {
        break;
      }
    }
    return left;
  }
  parseUnary(): Node | null {
    const t = this.peek();
    if (t && t.type === "op" && t.value === "-") {
      this.pos++;
      const operand = this.parseUnary();
      if (operand === null) return null;
      return { kind: "neg", operand };
    }
    return this.parseAtom();
  }
  parseAtom(): Node | null {
    const t = this.peek();
    if (t === undefined) return null;
    if (t.type === "num") {
      this.pos++;
      return { kind: "num", value: t.value };
    }
    if (t.type === "lparen") {
      this.pos++;
      const inner = this.parseExpr();
      if (inner === null) return null;
      const close = this.peek();
      if (!close || close.type !== "rparen") return null;
      this.pos++;
      return inner;
    }
    return null;
  }
  parse(): Node | null {
    const node = this.parseExpr();
    if (node === null) return null;
    if (this.pos !== this.tokens.length) return null;
    return node;
  }
}

// Evaluation
class DivByZero extends Error {}

function evaluate(node: Node): bigint {
  switch (node.kind) {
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
        case "/": {
          if (r === 0n) throw new DivByZero();
          return l / r;
        }
        case "%": {
          if (r === 0n) throw new DivByZero();
          return l % r;
        }
      }
    }
  }
}

// Process lines
const lines = input.split("\n");
const outputs: string[] = [];
for (const rawLine of lines) {
  const line = rawLine.replace(/\r$/, "");
  if (line.trim() === "") continue;

  const tokens = tokenize(line);
  if (tokens === null) {
    outputs.push("ERR parse");
    continue;
  }
  const parser = new Parser(tokens);
  const ast = parser.parse();
  if (ast === null) {
    outputs.push("ERR parse");
    continue;
  }
  try {
    const result = evaluate(ast);
    outputs.push(result.toString());
  } catch (e) {
    if (e instanceof DivByZero) {
      outputs.push("ERR div0");
    } else {
      throw e;
    }
  }
}

await Deno.stdout.write(
  new TextEncoder().encode(outputs.join("\n") + (outputs.length > 0 ? "\n" : "")),
);

type Token =
  | { kind: "num"; value: bigint }
  | { kind: "op"; value: "+" | "-" | "*" | "/" | "%" }
  | { kind: "lparen" }
  | { kind: "rparen" };

function tokenize(line: string): Token[] | null {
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
    return null;
  }
  return tokens;
}

type Node =
  | { kind: "num"; value: bigint }
  | { kind: "neg"; operand: Node }
  | { kind: "bin"; op: "+" | "-" | "*" | "/" | "%"; left: Node; right: Node };

class Parser {
  private tokens: Token[];
  private pos: number = 0;

  constructor(tokens: Token[]) {
    this.tokens = tokens;
  }

  parse(): Node | null {
    const expr = this.parseExpr();
    if (expr === null) return null;
    if (this.pos !== this.tokens.length) return null;
    return expr;
  }

  private peek(): Token | undefined {
    return this.tokens[this.pos];
  }

  private parseExpr(): Node | null {
    let left = this.parseTerm();
    if (left === null) return null;
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "+" || t.value === "-")) {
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

  private parseTerm(): Node | null {
    let left = this.parseUnary();
    if (left === null) return null;
    while (true) {
      const t = this.peek();
      if (t && t.kind === "op" && (t.value === "*" || t.value === "/" || t.value === "%")) {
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

  private parseUnary(): Node | null {
    const t = this.peek();
    if (t && t.kind === "op" && t.value === "-") {
      this.pos++;
      const operand = this.parseUnary();
      if (operand === null) return null;
      return { kind: "neg", operand };
    }
    return this.parseAtom();
  }

  private parseAtom(): Node | null {
    const t = this.peek();
    if (!t) return null;
    if (t.kind === "num") {
      this.pos++;
      return { kind: "num", value: t.value };
    }
    if (t.kind === "lparen") {
      this.pos++;
      const expr = this.parseExpr();
      if (expr === null) return null;
      const r = this.peek();
      if (!r || r.kind !== "rparen") return null;
      this.pos++;
      return expr;
    }
    return null;
  }
}

class DivZeroError extends Error {}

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
          if (r === 0n) throw new DivZeroError();
          return l / r;
        }
        case "%": {
          if (r === 0n) throw new DivZeroError();
          return l % r;
        }
      }
    }
  }
}

function processLine(line: string): string {
  const tokens = tokenize(line);
  if (tokens === null) return "ERR parse";
  const parser = new Parser(tokens);
  const ast = parser.parse();
  if (ast === null) return "ERR parse";
  try {
    return evaluate(ast).toString();
  } catch (e) {
    if (e instanceof DivZeroError) return "ERR div0";
    throw e;
  }
}

const decoder = new TextDecoder();
const encoder = new TextEncoder();
const buf = new Uint8Array(65536);
let pending = "";
const outParts: string[] = [];

while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  pending += decoder.decode(buf.subarray(0, n), { stream: true });
  let idx: number;
  while ((idx = pending.indexOf("\n")) !== -1) {
    let line = pending.slice(0, idx);
    pending = pending.slice(idx + 1);
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.trim() === "") continue;
    outParts.push(processLine(line));
  }
}

pending += decoder.decode();
if (pending.length > 0) {
  let line = pending;
  if (line.endsWith("\r")) line = line.slice(0, -1);
  if (line.trim() !== "") {
    outParts.push(processLine(line));
  }
}

if (outParts.length > 0) {
  await Deno.stdout.write(encoder.encode(outParts.join("\n") + "\n"));
}

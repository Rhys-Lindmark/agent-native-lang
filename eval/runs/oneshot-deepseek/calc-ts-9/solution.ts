type Token =
  | { kind: "num"; value: bigint }
  | { kind: "op"; value: "+" | "-" | "*" | "/" | "%" }
  | { kind: "lparen" }
  | { kind: "rparen" };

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
  private pos = 0;
  constructor(private tokens: Token[]) {}

  parse(): Node | null {
    if (this.tokens.length === 0) return null;
    const node = this.parseExpr();
    if (node === null) return null;
    if (this.pos !== this.tokens.length) return null;
    return node;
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
      const inner = this.parseExpr();
      if (inner === null) return null;
      const close = this.peek();
      if (!close || close.kind !== "rparen") return null;
      this.pos++;
      return inner;
    }
    return null;
  }
}

class DivByZero extends Error {}

function truncDiv(a: bigint, b: bigint): bigint {
  // BigInt division already truncates toward zero in JS/TS.
  return a / b;
}

function truncMod(a: bigint, b: bigint): bigint {
  // Remainder with sign of left operand: a % b in JS BigInt already has sign of a.
  return a % b;
}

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

function processLine(line: string): string | null {
  // Ignore blank lines (only spaces/tabs/CR considered blank)
  if (/^[ \t\r]*$/.test(line)) return null;
  const tokens = tokenize(line);
  if (tokens === null) return "ERR parse";
  const parser = new Parser(tokens);
  const ast = parser.parse();
  if (ast === null) return "ERR parse";
  try {
    const result = evaluate(ast);
    return result.toString();
  } catch (e) {
    if (e instanceof DivByZero) return "ERR div0";
    throw e;
  }
}

async function main() {
  const decoder = new TextDecoder();
  const encoder = new TextEncoder();
  const buf = new Uint8Array(65536);
  let leftover = "";
  const out: string[] = [];

  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      const line = leftover.slice(0, idx);
      leftover = leftover.slice(idx + 1);
      const res = processLine(line);
      if (res !== null) out.push(res + "\n");
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    const res = processLine(leftover);
    if (res !== null) out.push(res + "\n");
  }

  await Deno.stdout.write(encoder.encode(out.join("")));
}

await main();

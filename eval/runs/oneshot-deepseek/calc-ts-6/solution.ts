function tokenize(line: string): string[] | null {
  const tokens: string[] = [];
  let i = 0;
  while (i < line.length) {
    const c = line[i];
    if (c === " " || c === "\t") {
      i++;
    } else if (c >= "0" && c <= "9") {
      let j = i;
      while (j < line.length && line[j] >= "0" && line[j] <= "9") j++;
      tokens.push(line.slice(i, j));
      i = j;
    } else if ("+-*/%()".includes(c)) {
      tokens.push(c);
      i++;
    } else {
      return null;
    }
  }
  return tokens;
}

type ParseResult = { ok: true; value: bigint } | { ok: false };

class Parser {
  tokens: string[];
  pos: number;
  constructor(tokens: string[]) {
    this.tokens = tokens;
    this.pos = 0;
  }
  peek(): string | undefined {
    return this.tokens[this.pos];
  }
  expr(): ParseResult {
    let left = this.term();
    if (!left.ok) return left;
    while (true) {
      const t = this.peek();
      if (t === "+" || t === "-") {
        this.pos++;
        const right = this.term();
        if (!right.ok) return right;
        left = {
          ok: true,
          value: t === "+" ? left.value + right.value : left.value - right.value,
        };
      } else break;
    }
    return left;
  }
  term(): ParseResult {
    let left = this.unary();
    if (!left.ok) return left;
    while (true) {
      const t = this.peek();
      if (t === "*" || t === "/" || t === "%") {
        this.pos++;
        const right = this.unary();
        if (!right.ok) return right;
        if (t === "*") {
          left = { ok: true, value: left.value * right.value };
        } else {
          if (right.value === 0n) {
            // We must still parse the rest before reporting div0.
            // But we need to propagate div0 status. Use a sentinel.
            // Continue parsing to validate syntax; record div0.
            // We'll handle by returning a special marker.
            // Instead, track via a flag outside.
            // Simpler: throw a special object.
            throw { div0: true };
          }
          if (t === "/") {
            left = { ok: true, value: left.value / right.value };
          } else {
            left = { ok: true, value: left.value % right.value };
          }
        }
      } else break;
    }
    return left;
  }
  unary(): ParseResult {
    if (this.peek() === "-") {
      this.pos++;
      const v = this.unary();
      if (!v.ok) return v;
      return { ok: true, value: -v.value };
    }
    return this.atom();
  }
  atom(): ParseResult {
    const t = this.peek();
    if (t === undefined) return { ok: false };
    if (t === "(") {
      this.pos++;
      const v = this.expr();
      if (!v.ok) return v;
      if (this.peek() !== ")") return { ok: false };
      this.pos++;
      return v;
    }
    if (t >= "0" && t <= "9") {
      this.pos++;
      return { ok: true, value: BigInt(t) };
    }
    return { ok: false };
  }
}

function evaluate(line: string): string {
  const tokens = tokenize(line);
  if (tokens === null) return "ERR parse";
  const p = new Parser(tokens);
  let result: ParseResult;
  try {
    result = p.expr();
  } catch (e) {
    if (e && typeof e === "object" && "div0" in e) {
      // Need to validate full syntax: continue parsing? 
      // The throw happened mid-parse. We must validate rest of line.
      // Instead, restructure: parse fully, track div0 flag.
      // Fallback: re-parse with div0 flag.
      return reparseWithDiv0(tokens);
    }
    throw e;
  }
  if (!result.ok || p.pos !== tokens.length) return "ERR parse";
  return result.value.toString();
}

function reparseWithDiv0(tokens: string[]): string {
  // Parse fully, tracking div0 flag.
  let div0 = false;
  const p = new Parser(tokens);
  // We need parser variant that doesn't throw.
  // Re-implement expression evaluation with div0 flag.
  const res = evalExpr(p, () => div0 = true);
  if (!res.ok || p.pos !== tokens.length) return "ERR parse";
  if (div0) return "ERR div0";
  return res.value.toString();
}

function evalExpr(p: Parser, setDiv0: () => void): ParseResult {
  let left = evalTerm(p, setDiv0);
  if (!left.ok) return left;
  while (true) {
    const t = p.peek();
    if (t === "+" || t === "-") {
      p.pos++;
      const right = evalTerm(p, setDiv0);
      if (!right.ok) return right;
      left = {
        ok: true,
        value: t === "+" ? left.value + right.value : left.value - right.value,
      };
    } else break;
  }
  return left;
}

function evalTerm(p: Parser, setDiv0: () => void): ParseResult {
  let left = evalUnary(p, setDiv0);
  if (!left.ok) return left;
  while (true) {
    const t = p.peek();
    if (t === "*" || t === "/" || t === "%") {
      p.pos++;
      const right = evalUnary(p, setDiv0);
      if (!right.ok) return right;
      if (t === "*") {
        left = { ok: true, value: left.value * right.value };
      } else if (right.value === 0n) {
        setDiv0();
        left = { ok: true, value: 0n };
      } else if (t === "/") {
        left = { ok: true, value: left.value / right.value };
      } else {
        left = { ok: true, value: left.value % right.value };
      }
    } else break;
  }
  return left;
}

function evalUnary(p: Parser, setDiv0: () => void): ParseResult {
  if (p.peek() === "-") {
    p.pos++;
    const v = evalUnary(p, setDiv0);
    if (!v.ok) return v;
    return { ok: true, value: -v.value };
  }
  return evalAtom(p, setDiv0);
}

function evalAtom(p: Parser, setDiv0: () => void): ParseResult {
  const t = p.peek();
  if (t === undefined) return { ok: false };
  if (t === "(") {
    p.pos++;
    const v = evalExpr(p, setDiv0);
    if (!v.ok) return v;
    if (p.peek() !== ")") return { ok: false };
    p.pos++;
    return v;
  }
  if (t >= "0" && t <= "9") {
    p.pos++;
    return { ok: true, value: BigInt(t) };
  }
  return { ok: false };
}

function processLine(line: string): string {
  const tokens = tokenize(line);
  if (tokens === null) return "ERR parse";
  let div0 = false;
  const p = new Parser(tokens);
  const res = evalExpr(p, () => div0 = true);
  if (!res.ok || p.pos !== tokens.length) return "ERR parse";
  if (div0) return "ERR div0";
  return res.value.toString();
}

async function main() {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let leftover = "";
  const encoder = new TextEncoder();
  const out: string[] = [];
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    leftover += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = leftover.indexOf("\n")) !== -1) {
      let line = leftover.slice(0, idx);
      leftover = leftover.slice(idx + 1);
      if (line.endsWith("\r")) line = line.slice(0, -1);
      if (line.trim() === "") continue;
      out.push(processLine(line));
    }
  }
  leftover += decoder.decode();
  if (leftover.length > 0) {
    let line = leftover;
    if (line.endsWith("\r")) line = line.slice(0, -1);
    if (line.trim() !== "") out.push(processLine(line));
  }
  if (out.length > 0) {
    await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
  }
}

await main();

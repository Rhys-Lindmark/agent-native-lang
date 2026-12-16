type Node =
  | { k: "n"; v: bigint }
  | { k: "neg"; a: Node }
  | { k: "bin"; op: string; a: Node; b: Node };

class ParseError extends Error {}
class DivZero extends Error {}

function parse(s: string): Node {
  let i = 0;
  const skip = () => {
    while (i < s.length && (s[i] === " " || s[i] === "\t")) i++;
  };
  const expr = (): Node => {
    let a = term();
    for (;;) {
      skip();
      const c = s[i];
      if (c === "+" || c === "-") {
        i++;
        a = { k: "bin", op: c, a, b: term() };
      } else return a;
    }
  };
  const term = (): Node => {
    let a = unary();
    for (;;) {
      skip();
      const c = s[i];
      if (c === "*" || c === "/" || c === "%") {
        i++;
        a = { k: "bin", op: c, a, b: unary() };
      } else return a;
    }
  };
  const unary = (): Node => {
    skip();
    if (s[i] === "-") {
      i++;
      return { k: "neg", a: unary() };
    }
    return atom();
  };
  const atom = (): Node => {
    skip();
    const c = s[i];
    if (c === "(") {
      i++;
      const e = expr();
      skip();
      if (s[i] !== ")") throw new ParseError();
      i++;
      return e;
    }
    if (c !== undefined && c >= "0" && c <= "9") {
      const st = i;
      while (i < s.length && s[i] >= "0" && s[i] <= "9") i++;
      return { k: "n", v: BigInt(s.slice(st, i)) };
    }
    throw new ParseError();
  };
  const e = expr();
  skip();
  if (i < s.length) throw new ParseError();
  return e;
}

function ev(n: Node): bigint {
  switch (n.k) {
    case "n":
      return n.v;
    case "neg":
      return -ev(n.a);
    case "bin": {
      const a = ev(n.a);
      const b = ev(n.b);
      switch (n.op) {
        case "+": return a + b;
        case "-": return a - b;
        case "*": return a * b;
        case "/":
          if (b === 0n) throw new DivZero();
          return a / b;
        default:
          if (b === 0n) throw new DivZero();
          return a % b;
      }
    }
  }
}

const text = new TextDecoder().decode(await new Response(Deno.stdin.readable).arrayBuffer());
const out: string[] = [];
for (const raw of text.split("\n")) {
  const line = raw.replace(/\r$/, "");
  if (line.trim() === "") continue;
  try {
    out.push(ev(parse(line)).toString());
  } catch (e) {
    if (e instanceof DivZero) out.push("ERR div0");
    else if (e instanceof ParseError) out.push("ERR parse");
    else out.push("ERR parse");
  }
}
if (out.length) console.log(out.join("\n"));

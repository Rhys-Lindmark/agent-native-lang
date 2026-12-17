// Vow lexer and parser. Produces an AST with source positions.

export interface Pos { line: number; col: number }
export class VowError extends Error {
  constructor(public code: string, public pos: Pos | null, msg: string, public fix?: string, public extra?: string) {
    super(msg);
  }
}

// ------------------------------------------------------------------ lexer
export type TokKind = "int" | "str" | "id" | "op" | "nl" | "eof";
export interface Tok { k: TokKind; v: string; pos: Pos }

const KEYWORDS = new Set([
  "fn", "let", "var", "if", "else", "while", "for", "in", "return", "break", "continue", "match",
  "type", "law", "example", "requires", "ensures", "refines", "io", "and", "or", "not", "true", "false",
]);
const OPS = ["=>", "->", "==", "!=", "<=", ">=", "(", ")", "[", "]", "{", "}", ",", ":", ".", "+", "-", "*",
  "/", "%", "<", ">", "=", "|", "_"];
const CONTINUES = new Set(["+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=", "=", "=>", "->", ",", "(",
  "[", "{", "and", "or", "not", "|", ":"]);

export function lex(src: string): Tok[] {
  const toks: Tok[] = [];
  let i = 0, line = 1, col = 1;
  // v0.2: bracket stack; newlines are dropped inside ( and [ but count again inside { }
  const stack: string[] = [];
  const inParens = () => stack.length > 0 && stack[stack.length - 1] !== "{";
  const adv = (n: number) => {
    for (let k = 0; k < n; k++) {
      if (src[i] === "\n") { line++; col = 1; } else col++;
      i++;
    }
  };
  while (i < src.length) {
    const c = src[i];
    const pos = { line, col };
    if (c === "\n") {
      const prev = toks[toks.length - 1];
      const cont = prev && (prev.k === "op" || (prev.k === "id" && ["and", "or", "not"].includes(prev.v))) &&
        CONTINUES.has(prev.v);
      // v0.2: a line that starts with a binary operator continues the previous line
      const rest = src.slice(i + 1).replace(/^[ \t\r]*/, "");
      const contNext = /^(==|!=|<=|>=|&&|\|\||and\b|or\b|\+|\*)/.test(rest);
      if (!inParens() && prev && prev.k !== "nl" && !cont && !contNext) toks.push({ k: "nl", v: "\n", pos });
      adv(1);
      continue;
    }
    if (c === " " || c === "\t" || c === "\r") { adv(1); continue; }
    if (c === ";") {
      // v0.1: semicolons are accepted as statement separators
      const prev = toks[toks.length - 1];
      if (!inParens() && prev && prev.k !== "nl") toks.push({ k: "nl", v: "\n", pos });
      adv(1);
      continue;
    }
    if ((c === "&" && src[i + 1] === "&") || (c === "|" && src[i + 1] === "|")) {
      toks.push({ k: "id", v: c === "&" ? "and" : "or", pos }); // v0.1 aliases
      adv(2);
      continue;
    }
    if (c === "!" && src[i + 1] !== "=") { toks.push({ k: "id", v: "not", pos }); adv(1); continue; }
    if (c === "0" && (src[i + 1] === "x" || src[i + 1] === "X") && /[0-9a-fA-F]/.test(src[i + 2] ?? "")) {
      let j = i + 2;
      while (j < src.length && /[0-9a-fA-F_]/.test(src[j])) j++;
      toks.push({ k: "int", v: BigInt("0x" + src.slice(i + 2, j).replaceAll("_", "")).toString(), pos });
      adv(j - i);
      continue;
    }
    if (c === "/" && src[i + 1] === "/") { while (i < src.length && src[i] !== "\n") adv(1); continue; }
    if (/[0-9]/.test(c)) {
      let j = i;
      while (j < src.length && /[0-9_]/.test(src[j])) j++;
      if (src[j] === "." && /[0-9]/.test(src[j + 1] ?? "")) {
        throw new VowError("E101", pos, "Vow has no floating-point numbers", "use Int (exact integers); scale values (e.g. cents) if you need fractions");
      }
      toks.push({ k: "int", v: src.slice(i, j).replaceAll("_", ""), pos });
      adv(j - i);
      continue;
    }
    if (/[A-Za-z_]/.test(c) && !(c === "_" && !/[A-Za-z0-9_]/.test(src[i + 1] ?? ""))) {
      let j = i;
      while (j < src.length && /[A-Za-z0-9_]/.test(src[j])) j++;
      toks.push({ k: "id", v: src.slice(i, j), pos });
      adv(j - i);
      continue;
    }
    if (c === '"') {
      let j = i + 1, s = "";
      while (j < src.length && src[j] !== '"') {
        if (src[j] === "\n") throw new VowError("E102", pos, "unterminated string literal", 'close the string with " on the same line; use \\n for a newline');
        if (src[j] === "\\") {
          const e = src[j + 1];
          if (e === "n") s += "\n"; else if (e === "t") s += "\t"; else if (e === "r") s += "\r";
          else if (e === "\\") s += "\\"; else if (e === '"') s += '"'; else if (e === "0") s += "\0";
          else if (e === "u" && /^[0-9a-fA-F]{4}$/.test(src.slice(j + 2, j + 6))) {
            s += String.fromCharCode(parseInt(src.slice(j + 2, j + 6), 16));
            j += 4;
          } else if (e === "u" && src[j + 2] === "{") {
            const end = src.indexOf("}", j);
            s += String.fromCodePoint(parseInt(src.slice(j + 3, end), 16));
            j = end - 1;
          } else throw new VowError("E103", { line, col: col + (j - i) }, `unknown escape \\${e}`, "valid escapes: \\n \\t \\r \\\\ \\\" \\0 \\uXXXX \\u{hex}");
          j += 2;
        } else { s += src[j]; j++; }
      }
      if (j >= src.length) throw new VowError("E102", pos, "unterminated string literal", 'close the string with "');
      toks.push({ k: "str", v: s, pos });
      adv(j + 1 - i);
      continue;
    }
    const op = OPS.find((o) => src.startsWith(o, i));
    if (!op) {
      let hint = "remove it";
      if (c === ";") hint = "Vow ends statements with a newline; delete the `;`";
      if (c === "&" || c === "!") hint = "use `and`, `or`, `not`";
      if (c === "'") hint = 'strings use double quotes: "x"';
      throw new VowError("E104", pos, `unexpected character '${c}'`, hint);
    }
    if (op === "(" || op === "[" || op === "{") stack.push(op);
    if (op === ")" || op === "]" || op === "}") stack.pop();
    toks.push({ k: "op", v: op, pos });
    adv(op.length);
  }
  toks.push({ k: "nl", v: "\n", pos: { line, col } });
  toks.push({ k: "eof", v: "", pos: { line, col } });
  return toks;
}

// -------------------------------------------------------------------- AST
export type TypeExpr =
  | { t: "name"; name: string; args: TypeExpr[]; pos: Pos }
  | { t: "record"; fields: [string, TypeExpr][]; pos: Pos }
  | { t: "fn"; params: TypeExpr[]; ret: TypeExpr; pos: Pos }
  | { t: "tuple"; ts: TypeExpr[]; pos: Pos };

export type Expr =
  | { e: "int"; v: bigint; pos: Pos }
  | { e: "str"; v: string; pos: Pos }
  | { e: "bool"; v: boolean; pos: Pos }
  | { e: "name"; name: string; pos: Pos }
  | { e: "list"; items: Expr[]; pos: Pos }
  | { e: "record"; fields: [string, Expr][]; pos: Pos }
  | { e: "emptymap"; pos: Pos }
  | { e: "maplit"; entries: [Expr, Expr][]; pos: Pos }
  | { e: "tuple"; items: Expr[]; pos: Pos }
  | { e: "tupidx"; obj: Expr; i: number; pos: Pos }
  | { e: "block"; body: Stmt[]; pos: Pos }
  | { e: "call"; fn: Expr; args: Expr[]; pos: Pos }
  | { e: "index"; obj: Expr; idx: Expr; pos: Pos }
  | { e: "field"; obj: Expr; name: string; pos: Pos }
  | { e: "bin"; op: string; l: Expr; r: Expr; pos: Pos }
  | { e: "un"; op: string; x: Expr; pos: Pos }
  | { e: "lambda"; params: { name: string; type?: TypeExpr }[]; ret?: TypeExpr; body: Expr | Stmt[]; pos: Pos }
  | { e: "if"; cond: Expr; then: Stmt[]; els: Stmt[]; pos: Pos }
  | { e: "match"; subj: Expr; arms: Arm[]; pos: Pos };

export type Pattern =
  | { p: "wild"; pos: Pos }
  | { p: "ctor"; name: string; binds: string[]; pos: Pos }
  | { p: "lit"; v: bigint | string; pos: Pos };
export interface Arm { pat: Pattern; body: Stmt[]; pos: Pos }

export type Stmt =
  | { s: "let"; name: string; mut: boolean; type?: TypeExpr; init: Expr; pos: Pos; names?: string[]; rec?: boolean }
  | { s: "assign"; target: Expr; value: Expr; pos: Pos }
  | { s: "expr"; x: Expr; pos: Pos }
  | { s: "if"; cond: Expr; then: Stmt[]; els: Stmt[]; pos: Pos }
  | { s: "while"; cond: Expr; body: Stmt[]; pos: Pos }
  | { s: "for"; name: string; iter: Expr; body: Stmt[]; pos: Pos; names?: string[] }
  | { s: "return"; x?: Expr; pos: Pos }
  | { s: "break"; pos: Pos }
  | { s: "continue"; pos: Pos }
  | { s: "match"; subj: Expr; arms: Arm[]; pos: Pos };

export interface Param { name: string; type: TypeExpr; pos: Pos; mut?: boolean }
export interface FnDecl {
  d: "fn"; name: string; params: Param[]; ret?: TypeExpr; io: boolean; requires: Expr[]; ensures: Expr[];
  refines?: string; body: Stmt[]; pos: Pos;
}
export interface TypeDecl {
  d: "type"; name: string; pos: Pos;
  record?: [string, TypeExpr][];
  union?: { name: string; args: TypeExpr[] }[];
  alias?: TypeExpr;
}
export interface LawDecl { d: "law"; name: string; params: Param[]; requires: Expr[]; body: Expr; pos: Pos }
export interface ExampleDecl { d: "example"; x: Expr; pos: Pos; idx: number }
export type Decl = FnDecl | TypeDecl | LawDecl | ExampleDecl;

// ----------------------------------------------------------------- parser
export function parse(src: string): Decl[] {
  const toks = lex(src);
  let p = 0;
  let tupN = 0;
  const peek = (o = 0) => toks[p + o];
  const at = (v: string) => (peek().k === "op" || peek().k === "id") && peek().v === v;
  const atKw = (v: string) => peek().k === "id" && peek().v === v;
  const describe = (t: Tok) => t.k === "nl" ? "end of line" : t.k === "eof" ? "end of file" : `'${t.v}'`;
  const expect = (v: string, fix?: string) => {
    if (!at(v)) throw new VowError("E110", peek().pos, `expected '${v}' but found ${describe(peek())}`, fix ?? `insert '${v}'`);
    return toks[p++];
  };
  const skipNL = () => { while (peek().k === "nl") p++; };
  const ident = (what = "a name") => {
    const t = peek();
    if (t.k !== "id" || KEYWORDS.has(t.v)) {
      throw new VowError("E111", t.pos, `expected ${what} but found ${describe(t)}`,
        KEYWORDS.has(t.v) ? `'${t.v}' is a keyword; pick another name` : undefined);
    }
    p++;
    return t.v;
  };
  const endStmt = () => {
    if (peek().k === "nl") { skipNL(); return; }
    if (at("}") || peek().k === "eof") return;
    if (toks[p - 1]?.k === "op" && toks[p - 1].v === "}") return; // v0.2: `if c { ... } return x`
    // v0.2: a statement keyword can follow on the same line: `{ print(x) return }`
    if (peek().k === "id" && ["return", "break", "continue", "let", "var", "if", "while", "for", "match"].includes(peek().v)) return;
    throw new VowError("E112", peek().pos, `expected end of line but found ${describe(peek())}`,
      "put each statement on its own line");
  };

  function typeExpr(): TypeExpr {
    const pos = peek().pos;
    if (at("{")) {
      // v0.1: inline (anonymous, structural) record type
      p++;
      skipNL();
      const fields: [string, TypeExpr][] = [];
      while (!at("}")) {
        const f = ident("a field name");
        expect(":");
        fields.push([f, typeExpr()]);
        skipNL();
        if (!at("}")) { expect(","); skipNL(); }
      }
      expect("}");
      return { t: "record", fields, pos };
    }
    if (at("(")) {
      // v0.2: tuple type (A, B, ...)
      p++;
      const ts: TypeExpr[] = [];
      while (!at(")")) { ts.push(typeExpr()); if (!at(")")) expect(","); }
      expect(")");
      if (ts.length === 1) return ts[0];
      if (ts.length === 0) throw new VowError("E111", pos, "empty tuple type", "use a real type");
      return { t: "tuple", ts, pos };
    }
    if (atKw("fn")) {
      p++;
      expect("(");
      const params: TypeExpr[] = [];
      while (!at(")")) { params.push(typeExpr()); if (!at(")")) expect(","); }
      expect(")");
      expect("->");
      return { t: "fn", params, ret: typeExpr(), pos };
    }
    const name = ident("a type name");
    const args: TypeExpr[] = [];
    if (at("[")) {
      p++;
      while (!at("]")) { args.push(typeExpr()); if (!at("]")) expect(","); }
      expect("]");
    } else if (at("<")) {
      throw new VowError("E113", peek().pos, "type arguments use square brackets", `write ${name}[...] instead of ${name}<...>`);
    }
    return { t: "name", name, args, pos };
  }

  function params(): Param[] {
    expect("(");
    const ps: Param[] = [];
    skipNL();
    while (!at(")")) {
      const pos = peek().pos;
      let mut = false;
      if (atKw("var")) { p++; mut = true; }
      const name = ident("a parameter name");
      if (!at(":")) throw new VowError("E114", peek().pos, `parameter '${name}' needs a type`, `write ${name}: Int (or the right type)`);
      p++;
      ps.push({ name, type: typeExpr(), pos, mut });
      skipNL();
      if (!at(")")) { expect(","); skipNL(); }
    }
    expect(")");
    return ps;
  }

  function block(): Stmt[] {
    skipNL();
    expect("{", "blocks are written { ... }");
    skipNL();
    const out: Stmt[] = [];
    while (!at("}")) {
      if (peek().k === "eof") throw new VowError("E115", peek().pos, "unclosed block", "add a closing }");
      out.push(stmt());
    }
    expect("}");
    return out;
  }

  function stmt(): Stmt {
    const pos = peek().pos;
    if (atKw("let") || atKw("var")) {
      // v0.2: `let` locals may be reassigned like `var` (only parameters need `var`)
      p++;
      if (atKw("mut")) p++;
      let names: string[] | undefined;
      let name: string;
      if (at("(")) { names = bindNames(); name = "__tup" + (++tupN); }
      else if (at("_")) { p++; name = "_" + (++tupN); }
      else name = ident();
      let type: TypeExpr | undefined;
      if (at(":")) { p++; type = typeExpr(); }
      expect("=");
      const init = expr();
      endStmt();
      return { s: "let", name, mut: true, type, init, pos, names };
    }
    if (atKw("fn") && peek(1).k === "id") {
      // v0.2: nested named function, bound like a local (may call itself)
      p++;
      const name = ident("a function name");
      const ps = params();
      let ret: TypeExpr | undefined;
      if (at("->")) { p++; ret = typeExpr(); }
      const body = block();
      endStmt();
      return { s: "let", name, mut: false, init: { e: "lambda", params: ps, ret: ret ?? { t: "name", name: "Unit", args: [], pos }, body, pos }, pos, rec: true };
    }
    if (atKw("if")) { const x = ifParts(); endStmt(); return { s: "if", ...x, pos }; }
    if (peek().k === "id" && peek().v === "loop" && peek(1).v === "{") {
      // v0.2: loop { ... } is while true { ... }
      p++;
      const body = block();
      endStmt();
      return { s: "while", cond: { e: "bool", v: true, pos }, body, pos };
    }
    if (atKw("while")) {
      p++;
      const cond = expr();
      const body = block();
      endStmt();
      return { s: "while", cond, body, pos };
    }
    if (atKw("for")) {
      p++;
      let names: string[] | undefined;
      let name: string;
      if (at("(")) { names = bindNames(); name = "__tup" + (++tupN); }
      else if (at("_")) { p++; name = "_" + (++tupN); }
      else name = ident("a loop variable");
      if (!atKw("in")) throw new VowError("E116", peek().pos, "expected 'in' in for loop", "write: for x in xs { ... }");
      p++;
      const iter = expr();
      const body = block();
      endStmt();
      return { s: "for", name, iter, body, pos, names };
    }
    if (atKw("return")) {
      p++;
      if (peek().k === "nl" || at("}")) { endStmt(); return { s: "return", pos }; }
      const x = expr();
      endStmt();
      return { s: "return", x, pos };
    }
    if (atKw("break")) { p++; endStmt(); return { s: "break", pos }; }
    if (atKw("continue")) { p++; endStmt(); return { s: "continue", pos }; }
    if (atKw("match")) {
      const m = matchParts();
      endStmt();
      return { s: "match", ...m, pos };
    }
    const x = expr();
    if (at("=")) {
      p++;
      if (!["name", "index", "field"].includes(x.e)) {
        throw new VowError("E117", pos, "left side of '=' must be a variable, xs[i] or r.f");
      }
      const value = expr();
      endStmt();
      return { s: "assign", target: x, value, pos };
    }
    if (peek().k === "op" && ["+", "-", "*"].includes(peek().v) && peek(1).k === "op" && peek(1).v === "=") {
      throw new VowError("E118", peek().pos, `'${peek().v}=' is not supported`, `write x = x ${peek().v} ...`);
    }
    endStmt();
    return { s: "expr", x, pos };
  }

  function bindNames(): string[] {
    expect("(");
    const ns: string[] = [];
    while (!at(")")) {
      if (at("_")) { p++; ns.push("_" + (++tupN)); } else ns.push(ident("a binding name"));
      if (!at(")")) expect(",");
    }
    expect(")");
    return ns;
  }

  function ifParts(): { cond: Expr; then: Stmt[]; els: Stmt[] } {
    p++; // if
    const cond = expr();
    const then = block();
    let els: Stmt[] = [];
    const save = p;
    skipNL();
    if (atKw("else")) {
      p++;
      if (atKw("if")) {
        const pos = peek().pos;
        const x = ifParts();
        els = [{ s: "if", ...x, pos }];
      } else els = block();
    } else p = save;
    return { cond, then, els };
  }

  function matchParts(): { subj: Expr; arms: Arm[] } {
    p++; // match
    const subj = expr();
    skipNL();
    expect("{");
    skipNL();
    const arms: Arm[] = [];
    while (!at("}")) {
      const pos = peek().pos;
      const pat = pattern();
      expect("=>", "match arms are written Pattern => body");
      let body: Stmt[];
      if (at("{")) body = block();
      else {
        const bpos = peek().pos;
        if (atKw("break") || atKw("continue")) body = [{ s: toks[p++].v as "break" | "continue", pos: bpos }];
        else if (atKw("return")) {
          p++;
          if (peek().k === "nl" || at(",") || at("}")) body = [{ s: "return", pos: bpos }];
          else body = [{ s: "return", x: expr(), pos: bpos }];
        }
        else {
          const x = expr();
          if (at("=")) { p++; body = [{ s: "assign", target: x, value: expr(), pos: bpos }]; }
          else body = [{ s: "expr", x, pos: bpos }];
        }
      }
      if (at(",")) p++;
      skipNL();
      arms.push({ pat, body, pos });
    }
    expect("}");
    return { subj, arms };
  }

  function pattern(): Pattern {
    const pos = peek().pos;
    if (at("_")) { p++; return { p: "wild", pos }; }
    if (peek().k === "int") return { p: "lit", v: BigInt(toks[p++].v), pos };
    if (at("-") && peek(1).k === "int") { p++; return { p: "lit", v: -BigInt(toks[p++].v), pos }; }
    if (peek().k === "str") return { p: "lit", v: toks[p++].v, pos };
    const name = ident("a pattern (Constructor, Constructor(x), literal or _)");
    const binds: string[] = [];
    if (at("(")) {
      p++;
      while (!at(")")) {
        if (at("_")) { p++; binds.push("_"); } else binds.push(ident("a binding name"));
        if (!at(")")) expect(",");
      }
      expect(")");
    }
    return { p: "ctor", name, binds, pos };
  }

  const PREC: Record<string, number> = { or: 1, and: 2, "==": 4, "!=": 4, "<": 4, "<=": 4, ">": 4, ">=": 4, "+": 5, "-": 5, "*": 6, "/": 6, "%": 6 };

  function expr(minPrec = 1): Expr {
    let l = unary();
    for (;;) {
      if (peek().k === "nl" && peek(1).k === "id" && (peek(1).v === "and" || peek(1).v === "or")) skipNL();
      const t = peek();
      const op = t.v;
      const prec = (t.k === "op" || (t.k === "id" && (op === "and" || op === "or"))) ? PREC[op] : undefined;
      if (prec === undefined || prec < minPrec) return l;
      p++;
      const r = expr(prec + 1);
      if (prec === 4 && ["==", "!=", "<", "<=", ">", ">="].includes(peek().v) && peek().k === "op") {
        throw new VowError("E119", peek().pos, "comparisons cannot be chained", "write a < b and b < c");
      }
      l = { e: "bin", op, l, r, pos: t.pos };
    }
  }

  function unary(): Expr {
    const pos = peek().pos;
    if (at("-")) { p++; return { e: "un", op: "-", x: unary(), pos }; }
    if (atKw("not")) { p++; return { e: "un", op: "not", x: expr(3), pos }; }
    return postfix(primary());
  }

  function postfix(x: Expr): Expr {
    for (;;) {
      const pos = x.pos;
      if (at("(")) {
        p++;
        const args: Expr[] = [];
        skipNL();
        while (!at(")")) { args.push(expr()); skipNL(); if (!at(")")) { expect(","); skipNL(); } }
        expect(")");
        x = { e: "call", fn: x, args, pos };
      } else if (at("[")) {
        p++;
        const idx = expr();
        expect("]");
        x = { e: "index", obj: x, idx, pos };
      } else if (at(".") && peek(1).k === "int") {
        p++;
        x = { e: "tupidx", obj: x, i: Number(toks[p++].v), pos };
      } else if (at(".")) {
        p++;
        const name = ident("a field name");
        if (at("(")) {
          throw new VowError("E120", pos, `methods are not supported: '.${name}(...)'`,
            `call it as a function: ${name}(x, ...)`);
        }
        x = { e: "field", obj: x, name, pos };
      } else return x;
    }
  }

  function primary(): Expr {
    const t = peek();
    const pos = t.pos;
    if (t.k === "int") { p++; return { e: "int", v: BigInt(t.v), pos }; }
    if (t.k === "str") { p++; return { e: "str", v: t.v, pos }; }
    if (atKw("true") || atKw("false")) { p++; return { e: "bool", v: t.v === "true", pos }; }
    if (at("(")) {
      p++;
      skipNL();
      const x = expr();
      skipNL();
      if (at(",")) {
        // v0.2: tuple literal
        const items = [x];
        while (at(",")) { p++; skipNL(); if (at(")")) break; items.push(expr()); skipNL(); }
        expect(")");
        return { e: "tuple", items, pos };
      }
      expect(")");
      return x;
    }
    if (at("[")) {
      p++;
      const items: Expr[] = [];
      skipNL();
      while (!at("]")) { items.push(expr()); skipNL(); if (!at("]")) { expect(","); skipNL(); } }
      expect("]");
      return { e: "list", items, pos };
    }
    if (at("{")) {
      const save = p;
      p++;
      skipNL();
      if (at("}")) { p++; return { e: "emptymap", pos }; }
      const isRecord = peek().k === "id" && !KEYWORDS.has(peek().v) && peek(1).k === "op" && peek(1).v === ":";
      const isMap = (peek().k === "str" || peek().k === "int" || (at("-") && peek(1).k === "int")) &&
        (peek(1).v === ":" || peek(2).v === ":");
      if (isMap) {
        // v0.2: map literal {"k": v, ...}
        const entries: [Expr, Expr][] = [];
        while (!at("}")) {
          const k = expr();
          expect(":");
          entries.push([k, expr()]);
          skipNL();
          if (!at("}")) { expect(","); skipNL(); }
        }
        expect("}");
        return { e: "maplit", entries, pos };
      }
      if (!isRecord) {
        // v0.2: block expression { stmts; value }
        p = save;
        return { e: "block", body: block(), pos };
      }
      const fields: [string, Expr][] = [];
      while (!at("}")) {
        const name = ident("a field name");
        expect(":");
        fields.push([name, expr()]);
        skipNL();
        if (!at("}")) { expect(","); skipNL(); }
      }
      expect("}");
      return { e: "record", fields, pos };
    }
    if (atKw("fn")) {
      p++;
      expect("(");
      const ps: { name: string; type?: TypeExpr }[] = [];
      while (!at(")")) {
        const name = at("_") ? (p++, "_" + (++tupN)) : ident("a parameter name");
        let type: TypeExpr | undefined;
        if (at(":")) { p++; type = typeExpr(); }
        ps.push({ name, type });
        if (!at(")")) expect(",");
      }
      expect(")");
      let ret: TypeExpr | undefined;
      if (at("->")) { p++; ret = typeExpr(); }
      expect("=>", "lambdas are written fn(x) => expr");
      if (at("{")) return { e: "lambda", params: ps, ret, body: block(), pos };
      return { e: "lambda", params: ps, ret, body: expr(), pos };
    }
    if (atKw("if")) { const x = ifParts(); return { e: "if", ...x, pos }; }
    if (atKw("match")) { const m = matchParts(); return { e: "match", ...m, pos }; }
    if (t.k === "id" && !KEYWORDS.has(t.v)) { p++; return { e: "name", name: t.v, pos }; }
    if (t.k === "id" && (t.v === "null" || t.v === "nil" || t.v === "None")) { p++; return { e: "name", name: t.v, pos }; }
    let fix: string | undefined;
    if (t.v === "/" || t.v === "%") fix = "Int has no / or %; use quot/rem or fdiv/fmod";
    throw new VowError("E123", pos, `expected an expression but found ${describe(t)}`, fix);
  }

  const decls: Decl[] = [];
  let exampleIdx = 0;
  skipNL();
  while (peek().k !== "eof") {
    const pos = peek().pos;
    if (atKw("fn")) {
      p++;
      const name = ident("a function name");
      const ps = params();
      let ret: TypeExpr | undefined;
      if (at("->")) { p++; ret = typeExpr(); }
      let io = false;
      if (atKw("io")) { p++; io = true; }
      if (!io && ret === undefined && atKw("io")) { p++; io = true; }
      const requires: Expr[] = [], ensures: Expr[] = [];
      let refines: string | undefined;
      for (;;) {
        const save = p;
        skipNL();
        if (atKw("requires")) { p++; requires.push(expr()); }
        else if (atKw("ensures")) { p++; ensures.push(expr()); }
        else if (atKw("refines")) { p++; refines = ident("a function name"); }
        else if (atKw("io") && !io) { p++; io = true; }
        else { p = save; break; }
      }
      const body = block();
      endStmt();
      decls.push({ d: "fn", name, params: ps, ret, io, requires, ensures, refines, body, pos });
    } else if (atKw("type")) {
      p++;
      const name = ident("a type name");
      expect("=");
      skipNL();
      const BUILTIN_T = ["Int", "Str", "Bool", "List", "Map", "Opt"];
      if (at("(") || (peek().k === "id" && (BUILTIN_T.includes(peek().v) || (peek(1).k === "op" && peek(1).v === "[")))) {
        // v0.2: type alias
        const alias = typeExpr();
        endStmt();
        decls.push({ d: "type", name, alias, pos });
        continue;
      }
      if (at("{")) {
        p++;
        skipNL();
        const fields: [string, TypeExpr][] = [];
        while (!at("}")) {
          const f = ident("a field name");
          expect(":");
          fields.push([f, typeExpr()]);
          skipNL();
          if (!at("}")) { expect(","); skipNL(); }
        }
        expect("}");
        decls.push({ d: "type", name, record: fields, pos });
      } else {
        const variants: { name: string; args: TypeExpr[] }[] = [];
        if (at("|")) p++;
        for (;;) {
          const vn = ident("a constructor name");
          const args: TypeExpr[] = [];
          if (at("(")) {
            p++;
            while (!at(")")) { args.push(typeExpr()); if (!at(")")) expect(","); }
            expect(")");
          }
          variants.push({ name: vn, args });
          const save = p;
          skipNL();
          if (at("|")) { p++; skipNL(); continue; }
          // v0.2: one variant per line, without `|`
          if (peek().k === "id" && !KEYWORDS.has(peek().v) && /^[A-Z]/.test(peek().v)) continue;
          p = save;
          break;
        }
        decls.push({ d: "type", name, union: variants, pos });
      }
      endStmt();
    } else if (atKw("law")) {
      p++;
      const name = ident("a law name");
      const ps = at("(") ? params() : [];
      const requires: Expr[] = [];
      for (;;) {
        const save = p;
        skipNL();
        if (atKw("requires")) { p++; requires.push(expr()); } else { p = save; break; }
      }
      skipNL();
      expect("=>", "laws are written law name(x: T) => condition");
      const body = expr();
      endStmt();
      decls.push({ d: "law", name, params: ps, requires, body, pos });
    } else if (atKw("example")) {
      p++;
      const x = expr();
      endStmt();
      decls.push({ d: "example", x, pos, idx: ++exampleIdx });
    } else {
      throw new VowError("E124", pos, `expected fn, type, law or example at top level but found ${describe(peek())}`,
        "statements go inside fn main() io { ... }");
    }
  }
  return decls;
}

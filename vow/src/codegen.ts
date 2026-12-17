// Vow -> JavaScript code generation.
import { Program, Type, prune, BUILTINS } from "./check.ts";
import { Expr, FnDecl, LawDecl, Stmt, VowError } from "./syntax.ts";

const BUILTINS_WITH_LINE = new Set(["split", "ord", "chr", "repeat", "pop", "insert", "remove_at", "quot", "rem",
  "fdiv", "fmod", "pow", "fail"]);

export function typeDesc(t: Type): unknown {
  t = prune(t);
  switch (t.k) {
    case "List": case "Opt": return { k: t.k, t: typeDesc(t.t) };
    case "Map": return { k: "Map", key: typeDesc(t.key), val: typeDesc(t.val) };
    case "Named": return { k: "Named", name: t.name };
    case "Var": return { k: "Int" }; // unconstrained: any type works; pick Int
    case "Fn": return { k: "Fn" };
    case "Tuple": return { k: "Tuple", ts: t.ts.map(typeDesc) };
    default: return { k: t.k };
  }
}

export function generate(prog: Program, src: string, mode: "run" | "check", noContracts = false): string {
  const srcLines = src.split("\n");
  let tmp = 0;
  const T = (x: Expr) => prune(prog.exprTypes.get(x) ?? { k: "Unit" });
  const local = (n: string) => `v_${n}`;
  const out: string[] = [];

  function expr(x: Expr, locals: Set<string>): string {
    switch (x.e) {
      case "int": return `${x.v}n`;
      case "str": return JSON.stringify(x.v);
      case "bool": return String(x.v);
      case "name": {
        if (locals.has(x.name)) return local(x.name);
        if (x.name === "None") return "R.None";
        const c = prog.ctors.get(x.name);
        if (c) return `{$: ${JSON.stringify(x.name)}, v: []}`;
        if (prog.fns.has(x.name)) return `f_${x.name}`;
        if (BUILTINS.includes(x.name)) return `R.B.${x.name}`;
        return local(x.name);
      }
      case "list": return `[${x.items.map((i) => expr(i, locals)).join(", ")}]`;
      case "emptymap": {
        const t = T(x);
        return t.k === "Named" ? "{}" : "new Map()";
      }
      case "record": return `{${x.fields.map(([f, v]) => `${JSON.stringify(f)}: ${expr(v, locals)}`).join(", ")}}`;
      case "maplit": return `new Map([${x.entries.map(([k, v]) => `[${expr(k, locals)}, ${expr(v, locals)}]`).join(", ")}])`;
      case "tuple": return `[${x.items.map((i) => expr(i, locals)).join(", ")}]`;
      case "tupidx": return `${expr(x.obj, locals)}[${x.i}]`;
      case "block": {
        noEscape(x.body);
        return `(() => {\n${valueBlock(x.body, locals)}})()`;
      }
      case "field": return `${expr(x.obj, locals)}[${JSON.stringify(x.name)}]`;
      case "index": {
        const ot = T(x.obj);
        const line = x.pos.line;
        if (ot.k === "Str") return `R.sidx(${expr(x.obj, locals)}, ${expr(x.idx, locals)}, ${line})`;
        if (ot.k === "Map") return `R.mget(${expr(x.obj, locals)}, ${expr(x.idx, locals)}, ${line})`;
        return `R.idx(${expr(x.obj, locals)}, ${expr(x.idx, locals)}, ${line})`;
      }
      case "un": return x.op === "-" ? `(-${expr(x.x, locals)})` : `(!${expr(x.x, locals)})`;
      case "bin": {
        const l = expr(x.l, locals), r = expr(x.r, locals);
        const lt = T(x.l);
        switch (x.op) {
          case "and": return `(${l} && ${r})`;
          case "or": return `(${l} || ${r})`;
          case "==": return ["Int", "Str", "Bool"].includes(lt.k) ? `(${l} === ${r})` : `R.eq(${l}, ${r})`;
          case "!=": return ["Int", "Str", "Bool"].includes(lt.k) ? `(${l} !== ${r})` : `!R.eq(${l}, ${r})`;
          case "<": return lt.k === "Int" ? `(${l} < ${r})` : `R.lt(${l}, ${r})`;
          case "<=": return lt.k === "Int" ? `(${l} <= ${r})` : `R.le(${l}, ${r})`;
          case ">": return lt.k === "Int" ? `(${l} > ${r})` : `R.gt(${l}, ${r})`;
          case ">=": return lt.k === "Int" ? `(${l} >= ${r})` : `R.ge(${l}, ${r})`;
          case "+": return lt.k === "List" ? `R.cat(${l}, ${r})` : `(${l} + ${r})`;
          case "-": return `(${l} - ${r})`;
          case "*": return `(${l} * ${r})`;
        }
        throw new Error("op " + x.op);
      }
      case "lambda": {
        const inner = new Set(locals);
        x.params.forEach((p) => inner.add(p.name));
        const ps = x.params.map((p) => local(p.name)).join(", ");
        if (Array.isArray(x.body)) return `((${ps}) => {\n${block(x.body, inner, 1)}})`;
        return `((${ps}) => ${expr(x.body, inner)})`;
      }
      case "if": {
        if (x.then.length === 1 && x.then[0].s === "expr" && x.els.length === 1 && x.els[0].s === "expr") {
          return `(${expr(x.cond, locals)} ? ${expr(x.then[0].x, locals)} : ${expr(x.els[0].x, locals)})`;
        }
        noEscape([...x.then, ...x.els]);
        return `(() => { if (${expr(x.cond, locals)}) {\n${valueBlock(x.then, locals)}} else {\n${valueBlock(x.els, locals)}} })()`;
      }
      case "match": {
        noEscape(x.arms.flatMap((a) => a.body));
        return `(() => {\n${matchCode(x.subj, x.arms, locals, (b, l) => valueBlock(b, l))}\n})()`;
      }
      case "call": {
        const line = x.pos.line;
        if (x.fn.e === "name" && !locals.has(x.fn.name)) {
          const n = x.fn.name;
          const args = x.args.map((a) => expr(a, locals));
          if (n === "Some") return `R.Some(${args[0]})`;
          if (prog.ctors.has(n)) return `{$: ${JSON.stringify(n)}, v: [${args.join(", ")}]}`;
          if (prog.fns.has(n)) return `f_${n}(${args.join(", ")})`;
          if (BUILTINS_WITH_LINE.has(n)) return `R.B.${n}(${args.join(", ")}, ${line})`;
          return `R.B.${n}(${args.join(", ")})`;
        }
        return `${expr(x.fn, locals)}(${x.args.map((a) => expr(a, locals)).join(", ")})`;
      }
    }
  }

  function noEscape(stmts: Stmt[]) {
    const walk = (ss: Stmt[]) => {
      for (const s of ss) {
        if (s.s === "return" || s.s === "break" || s.s === "continue") {
          throw new VowError("E243", s.pos, `'${s.s}' inside an if/match expression is not supported`,
            "use an if/match statement instead of an expression here");
        }
        if (s.s === "if") { walk(s.then); walk(s.els); }
        if (s.s === "match") s.arms.forEach((a) => walk(a.body));
      }
    };
    walk(stmts);
  }

  function valueBlock(stmts: Stmt[], locals: Set<string>): string {
    const inner = new Set(locals);
    const body = stmts.slice(0, -1).map((s) => stmt(s, inner, 1)).join("");
    const last = stmts[stmts.length - 1];
    if (last.s === "expr") return body + `return ${expr(last.x, inner)};\n`;
    if (last.s === "if") {
      return body + `return ${expr({ e: "if", cond: last.cond, then: last.then, els: last.els, pos: last.pos }, inner)};\n`;
    }
    if (last.s === "match") {
      return body + `return ${expr({ e: "match", subj: last.subj, arms: last.arms, pos: last.pos }, inner)};\n`;
    }
    return body + stmt(last, inner, 1);
  }

  function matchCode(subj: Expr, arms: { pat: import("./syntax.ts").Pattern; body: Stmt[] }[], locals: Set<string>,
    body: (b: Stmt[], l: Set<string>) => string): string {
    const m = `__m${++tmp}`;
    let code = `const ${m} = ${expr(subj, locals)};\n`;
    arms.forEach((a, i) => {
      const pt = a.pat;
      const inner = new Set(locals);
      let cond: string, binds = "";
      if (pt.p === "wild") cond = "true";
      else if (pt.p === "lit") cond = `${m} === ${typeof pt.v === "bigint" ? pt.v + "n" : JSON.stringify(pt.v)}`;
      else {
        cond = `${m}.$ === ${JSON.stringify(pt.name)}`;
        pt.binds.forEach((b, j) => {
          if (b !== "_") { inner.add(b); binds += `const ${local(b)} = ${m}.v[${j}];\n`; }
        });
      }
      code += `${i ? "else " : ""}if (${cond}) {\n${binds}${body(a.body, inner)}}\n`;
    });
    code += `else { R.err("E607", "no match arm matched", ${(subj as { pos: { line: number } }).pos.line}); }`;
    return code;
  }

  function block(stmts: Stmt[], locals: Set<string>, ind: number): string {
    const inner = new Set(locals);
    return stmts.map((s) => stmt(s, inner, ind)).join("");
  }

  function stmt(s: Stmt, locals: Set<string>, ind: number): string {
    const pad = "  ".repeat(ind);
    switch (s.s) {
      case "let": {
        if (s.rec) locals.add(s.name);
        let code = `${pad}let ${local(s.name)} = ${expr(s.init, locals)};\n`;
        locals.add(s.name);
        if (s.names) {
          s.names.forEach((n, i) => { code += `${pad}let ${local(n)} = ${local(s.name)}[${i}];\n`; locals.add(n); });
        }
        return code;
      }
      case "assign": {
        const t = s.target;
        const v = expr(s.value, locals);
        if (t.e === "name") return `${pad}${local(t.name)} = ${v};\n`;
        if (t.e === "field") return `${pad}${expr(t.obj, locals)}[${JSON.stringify(t.name)}] = ${v};\n`;
        if (t.e === "index") {
          const ot = prune(prog.exprTypes.get(t.obj)!);
          if (ot.k === "Map") return `${pad}${expr(t.obj, locals)}.set(${expr(t.idx, locals)}, ${v});\n`;
          return `${pad}R.setIdx(${expr(t.obj, locals)}, ${expr(t.idx, locals)}, ${v}, ${s.pos.line});\n`;
        }
        throw new Error("bad target");
      }
      case "expr": {
        if (s.x.e === "if" || s.x.e === "match") {
          // statement-position if/match expression: run for effects
          if (s.x.e === "if") return stmt({ s: "if", cond: s.x.cond, then: s.x.then, els: s.x.els, pos: s.pos }, locals, ind);
          return stmt({ s: "match", subj: s.x.subj, arms: s.x.arms, pos: s.pos }, locals, ind);
        }
        return `${pad}${expr(s.x, locals)};\n`;
      }
      case "if":
        return `${pad}if (${expr(s.cond, locals)}) {\n${block(s.then, locals, ind + 1)}${pad}}` +
          (s.els.length ? ` else {\n${block(s.els, locals, ind + 1)}${pad}}\n` : "\n");
      case "while":
        return `${pad}while (${expr(s.cond, locals)}) {\n${pad}  R.tick(${s.pos.line});\n${block(s.body, locals, ind + 1)}${pad}}\n`;
      case "for": {
        const inner = new Set(locals);
        inner.add(s.name);
        const it = s.iter;
        if (it.e === "call" && it.fn.e === "name" && it.fn.name === "range" && !locals.has("range") && it.args.length === 2) {
          const hi = `__hi${++tmp}`;
          return `${pad}for (let ${local(s.name)} = ${expr(it.args[0], locals)}, ${hi} = ${expr(it.args[1], locals)}; ${local(s.name)} < ${hi}; ${local(s.name)}++) {\n` +
            `${pad}  R.tick(${s.pos.line});\n${block(s.body, inner, ind + 1)}${pad}}\n`;
        }
        const t = prune(prog.exprTypes.get(it)!);
        const src = t.k === "Map" ? `[...${expr(it, locals)}.keys()]` : t.k === "List" ? `[...${expr(it, locals)}]` : expr(it, locals);
        let unpack = "";
        if (s.names) s.names.forEach((n, i) => { unpack += `${pad}  let ${local(n)} = ${local(s.name)}[${i}];\n`; inner.add(n); });
        return `${pad}for (const ${local(s.name)} of ${src}) {\n${pad}  R.tick(${s.pos.line});\n${unpack}${block(s.body, inner, ind + 1)}${pad}}\n`;
      }
      case "return": return `${pad}return${s.x ? " " + expr(s.x, locals) : ""};\n`;
      case "break": return `${pad}break;\n`;
      case "continue": return `${pad}continue;\n`;
      case "match": return pad + matchCode(s.subj, s.arms, locals, (b, l) => block(b, l, ind + 1)).replaceAll("\n", "\n" + pad) + "\n";
    }
  }

  const srcOf = (line: number) => (srcLines[line - 1] ?? "").trim();

  // functions
  for (const d of prog.decls) {
    if (d.d !== "fn") continue;
    const locals = new Set(d.params.map((p) => p.name));
    const ps = d.params.map((p) => local(p.name)).join(", ");
    const body = block(d.body, locals, 1);
    // `vow build --no-contracts` drops runtime contract checks (used only by eval/gate_audit.py).
    if ((!d.requires.length && !d.ensures.length) || noContracts) {
      out.push(`function f_${d.name}(${ps}) {\n${body}}\n`);
      continue;
    }
    out.push(`function f_${d.name}$impl(${ps}) {\n${body}}\n`);
    let wrap = `function f_${d.name}(${ps}) {\n`;
    d.requires.forEach((r) => {
      wrap += `  if (!(${expr(r, locals)})) R.err("E620", ${JSON.stringify(`requires of ${d.name} failed: ${srcOf(r.pos.line).replace(/^requires\s+/, "")}`)} + " with " + ${JSON.stringify(d.params.map((p) => p.name))}.map((n, i) => n + " = " + R.repr([${ps}][i])).join(", "), ${r.pos.line});\n`;
    });
    wrap += `  const v_result = f_${d.name}$impl(${ps});\n`;
    const el = new Set([...locals, "result"]);
    d.ensures.forEach((e) => {
      wrap += `  if (!(${expr(e, el)})) R.err("E621", ${JSON.stringify(`ensures of ${d.name} failed: ${srcOf(e.pos.line).replace(/^ensures\s+/, "")}`)} + " with " + ${JSON.stringify(d.params.map((p) => p.name))}.map((n, i) => n + " = " + R.repr([${ps}][i])).join(", ") + ", result = " + R.repr(v_result), ${e.pos.line});\n`;
    });
    wrap += `  return v_result;\n}\n`;
    out.push(wrap);
  }

  if (mode === "check") {
    const types: Record<string, unknown> = {};
    for (const [n, d] of prog.types) {
      types[n] = d.record
        ? { record: d.record.map(([f]) => [f, typeDesc(prog.records.get(n)!.get(f)!)]) }
        : { union: d.union!.map((v) => ({ name: v.name })) };
    }
    // fill resolved field/ctor types
    for (const [n, d] of prog.types) {
      if (d.union) (types[n] as { union: { name: string; args?: unknown[] }[] }).union.forEach((v) => { v.args = prog.ctors.get(v.name)!.args.map(typeDesc); });
    }
    const ex: string[] = [];
    for (const d of prog.decls) {
      if (d.d === "example") ex.push(`{line: ${d.pos.line}, src: ${JSON.stringify(srcOf(d.pos.line))}, fn: () => ${expr(d.x, new Set())}}`);
    }
    const laws: string[] = [];
    for (const [d, pts] of prog.lawParams) {
      const names = d.params.map((p) => p.name);
      const locals = new Set(names);
      const ps = names.map(local).join(", ");
      const req = d.requires.length ? d.requires.map((r) => `(${expr(r, locals)})`).join(" && ") : "true";
      const tds = JSON.stringify(pts.map(typeDesc));
      if (d.d === "law") {
        const law = d as LawDecl;
        const b = law.body;
        const sides = b.e === "bin" && b.op === "=="
          ? `, lhs: (${ps}) => ${expr(b.l, locals)}, rhs: (${ps}) => ${expr(b.r, locals)}, lsrc: ${JSON.stringify(sideSrc(b, "l"))}, rsrc: ${JSON.stringify(sideSrc(b, "r"))}`
          : "";
        laws.push(`{kind: "law", name: ${JSON.stringify(law.name)}, line: ${law.pos.line}, params: ${JSON.stringify(names)}, types: ${tds}, req: (${ps}) => ${req}, body: (${ps}) => ${expr(law.body, locals)}${sides}}`);
      } else {
        const f = d as FnDecl;
        const reqF = f.requires.length ? f.requires.map((r) => `(${expr(r, locals)})`).join(" && ") : "true";
        const body = f.refines ? `R.eq(f_${f.name}(${ps}), f_${f.refines}(${ps}))` : `(f_${f.name}(${ps}), true)`;
        const sides = f.refines ? `, lhs: (${ps}) => f_${f.name}(${ps}), rhs: (${ps}) => f_${f.refines}(${ps}), lsrc: ${JSON.stringify(`${f.name}(${names.join(", ")})`)}, rsrc: ${JSON.stringify(`${f.refines}(${names.join(", ")})`)}` : "";
        laws.push(`{kind: ${JSON.stringify(f.refines ? "refines" : "contract")}, name: ${JSON.stringify(f.name)}, line: ${f.pos.line}, params: ${JSON.stringify(names)}, types: ${tds}, req: (${ps}) => ${reqF}, body: (${ps}) => ${body}${sides}}`);
      }
    }
    out.push(`export const __types = ${JSON.stringify(types)};\n`);
    out.push(`export const __examples = [\n${ex.join(",\n")}\n];\n`);
    out.push(`export const __laws = [\n${laws.join(",\n")}\n];\n`);
    out.push(`export { R };\n`);
  } else {
    out.push(`R.runMain(f_main);\n`);
  }
  return out.join("");

  function sideSrc(b: Expr & { e: "bin" }, side: "l" | "r"): string {
    // best-effort source text of each side of a top-level `==` (same line only)
    const line = srcLines[b.pos.line - 1] ?? "";
    if (b.l.pos.line !== b.pos.line) return side;
    return side === "l" ? line.slice(b.l.pos.col - 1, b.pos.col - 1).trim() : line.slice(b.pos.col + 1).trim();
  }
}

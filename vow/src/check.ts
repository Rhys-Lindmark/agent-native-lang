// Vow type and effect checker: unification-based inference with annotated
// function signatures. Annotates the AST with resolved types for codegen.
import { Decl, Expr, FnDecl, LawDecl, Pattern, Pos, Stmt, TypeDecl, TypeExpr, VowError } from "./syntax.ts";

export type Type =
  | { k: "Int" } | { k: "Bool" } | { k: "Str" } | { k: "Unit" }
  | { k: "List"; t: Type } | { k: "Map"; key: Type; val: Type } | { k: "Opt"; t: Type }
  | { k: "Named"; name: string }
  | { k: "Fn"; params: Type[]; ret: Type }
  | { k: "Tuple"; ts: Type[] }
  | { k: "Var"; id: number; ref: Type | null; cls?: string };

const INT: Type = { k: "Int" }, BOOL: Type = { k: "Bool" }, STR: Type = { k: "Str" }, UNIT: Type = { k: "Unit" };
const List = (t: Type): Type => ({ k: "List", t });
const MapT = (key: Type, val: Type): Type => ({ k: "Map", key, val });
const Opt = (t: Type): Type => ({ k: "Opt", t });
const Fn = (params: Type[], ret: Type): Type => ({ k: "Fn", params, ret });

let varId = 0;
const fresh = (cls?: string): Type => ({ k: "Var", id: ++varId, ref: null, cls });

export function prune(t: Type): Type {
  while (t.k === "Var" && t.ref) t = t.ref;
  return t;
}

export function show(t: Type): string {
  t = prune(t);
  switch (t.k) {
    case "List": return `List[${show(t.t)}]`;
    case "Map": return `Map[${show(t.key)}, ${show(t.val)}]`;
    case "Opt": return `Opt[${show(t.t)}]`;
    case "Named": return t.name;
    case "Fn": return `fn(${t.params.map(show).join(", ")}) -> ${show(t.ret)}`;
    case "Tuple": return `(${t.ts.map(show).join(", ")})`;
    case "Var": return "?";
    default: return t.k;
  }
}

// Classes for overloaded built-ins, checked when a variable is resolved.
const CLASSES: Record<string, (t: Type) => boolean> = {
  Addable: (t) => ["Int", "Str", "List"].includes(t.k),
  Ordered: (t) => ["Int", "Str", "Tuple"].includes(t.k),
  Sized: (t) => ["List", "Str", "Map"].includes(t.k),
  Key: (t) => ["Int", "Str"].includes(t.k),
  SortKey: (t) => ["Int", "Str", "Tuple"].includes(t.k) || (t.k === "List"),
  Showable: (t) => ["Int", "Str", "Bool"].includes(t.k),
  Iterable: (t) => ["List", "Str", "Map"].includes(t.k),
};

export interface FnSig { params: Type[]; ret: Type; io: boolean; decl?: FnDecl }

export interface Program {
  decls: Decl[];
  types: Map<string, TypeDecl>;
  ctors: Map<string, { type: string; args: Type[]; idx: number }>;
  fns: Map<string, FnSig>;
  // resolved type of every expression, for codegen / generators
  exprTypes: Map<Expr, Type>;
  lawParams: Map<LawDecl | FnDecl, Type[]>;
  records: Map<string, Map<string, Type>>;
  warnings: VowError[];
}

const BUILTIN_TYPES = new Set(["Int", "Bool", "Str", "List", "Map", "Opt"]);
const IO_BUILTINS = new Set(["read_all", "read_lines", "print", "write"]);

function builtinSig(name: string): { params: Type[]; ret: Type; variadicMin?: number } | null {
  const a = fresh(), b = fresh(), c = fresh();
  switch (name) {
    case "len": { const s = fresh("Sized"); return { params: [s], ret: INT }; }
    case "str": return { params: [fresh("Showable")], ret: STR };
    case "parse_int": return { params: [STR], ret: Opt(INT) };
    case "chars": return { params: [STR], ret: List(STR) };
    case "split": return { params: [STR, STR], ret: List(STR) };
    case "words": return { params: [STR], ret: List(STR) };
    case "join": return { params: [List(STR), STR], ret: STR };
    case "trim": case "lower": case "upper": return { params: [STR], ret: STR };
    case "starts_with": case "ends_with": return { params: [STR, STR], ret: BOOL };
    case "find": return { params: [STR, STR], ret: INT };
    case "ord": return { params: [STR], ret: INT };
    case "chr": return { params: [INT], ret: STR };
    case "repeat": return { params: [STR, INT], ret: STR };
    case "is_letter": case "is_digit": case "is_space": return { params: [STR], ret: BOOL };
    case "push": return { params: [List(a), a], ret: UNIT };
    case "pop": return { params: [List(a)], ret: a };
    case "insert": return { params: [List(a), INT, a], ret: UNIT };
    case "remove_at": return { params: [List(a), INT], ret: a };
    case "has": { const k = fresh("Key"); return { params: [MapT(k, b), k], ret: BOOL }; }
    case "get": { const k = fresh("Key"); return { params: [MapT(k, b), k], ret: Opt(b) }; }
    case "get_or": { const k = fresh("Key"); return { params: [MapT(k, b), k, b], ret: b }; }
    case "keys": { const k = fresh("Key"); return { params: [MapT(k, b)], ret: List(k) }; }
    case "values": { const k = fresh("Key"); return { params: [MapT(k, b)], ret: List(b) }; }
    case "delete": { const k = fresh("Key"); return { params: [MapT(k, b), k], ret: UNIT }; }
    case "sort": { const o = fresh("Ordered"); return { params: [List(o)], ret: List(o) }; }
    case "sort_by": { const k = fresh("SortKey"); return { params: [List(a), Fn([a], k)], ret: List(a) }; }
    case "reverse": return { params: [List(a)], ret: List(a) };
    case "contains": return { params: [List(a), a], ret: BOOL };
    case "index_of": return { params: [List(a), a], ret: INT };
    case "map": return { params: [List(a), Fn([a], b)], ret: List(b) };
    case "filter": return { params: [List(a), Fn([a], BOOL)], ret: List(a) };
    case "fold": return { params: [List(a), b, Fn([b, a], b)], ret: b };
    case "all": case "any": return { params: [List(a), Fn([a], BOOL)], ret: BOOL };
    case "sum": return { params: [List(INT)], ret: INT };
    case "min": case "max": { const o = fresh("Ordered"); return { params: [o, o], ret: o }; }
    case "abs": return { params: [INT], ret: INT };
    case "quot": case "rem": case "fdiv": case "fmod": case "pow": return { params: [INT, INT], ret: INT };
    case "range": return { params: [INT, INT], ret: List(INT) };
    case "unwrap_or": return { params: [Opt(a), a], ret: a };
    case "is_some": return { params: [Opt(a)], ret: BOOL };
    case "fail": return { params: [STR], ret: c };
    case "read_all": return { params: [], ret: STR };
    case "read_lines": return { params: [], ret: List(STR) };
    case "print": return { params: [fresh("Showable")], ret: UNIT };
    case "write": return { params: [STR], ret: UNIT };
    case "slice": { const s = fresh("Sized"); return { params: [s, INT, INT], ret: s }; }
  }
  return null;
}
export const BUILTINS = ["len", "str", "parse_int", "chars", "split", "words", "join", "trim", "lower", "upper",
  "starts_with", "ends_with", "find", "ord", "chr", "repeat", "is_letter", "is_digit", "is_space", "push", "pop",
  "insert", "remove_at", "has", "get", "get_or", "keys", "values", "delete", "sort", "sort_by", "reverse",
  "contains", "index_of", "map", "filter", "fold", "all", "any", "sum", "min", "max", "abs", "quot", "rem", "fdiv",
  "fmod", "pow", "range", "unwrap_or", "is_some", "fail", "read_all", "read_lines", "print", "write", "slice"];

const COMMON_MISTAKES: Record<string, string> = {
  length: "use len(x)", size: "use len(x)", append: "use push(xs, v)", println: "use print(x)",
  input: "use read_lines() or read_all()", int: "use parse_int(s), which returns Opt[Int]",
  to_string: "use str(x)", toString: "use str(x)", string: "use str(x)", sorted: "use sort(xs) or sort_by(xs, key)",
  null: "Vow has no null; use Opt[T] with Some(x) / None", nil: "Vow has no null; use Opt[T] with Some(x) / None",
  divmod: "use quot/rem or fdiv/fmod", floor_div: "use fdiv(a, b)", mod: "use rem(a, b) or fmod(a, b)",
  strip: "use trim(s)", lowercase: "use lower(s)", contains_key: "use has(m, k)", split_whitespace: "use words(s)",
};

export function check(decls: Decl[]): Program {
  varId = 0;
  const prog: Program = {
    decls, types: new Map(), ctors: new Map(), fns: new Map(), exprTypes: new Map(), lawParams: new Map(),
    records: new Map(), warnings: [],
  };
  const errors: VowError[] = [];

  // ---- collect types
  for (const d of decls) {
    if (d.d !== "type") continue;
    if (BUILTIN_TYPES.has(d.name) || prog.types.has(d.name)) {
      throw new VowError("E201", d.pos, `type '${d.name}' is already defined`, "pick another name");
    }
    prog.types.set(d.name, d);
  }
  const anonRecords = new Set<string>();
  const aliases = new Map<string, TypeExpr>();
  for (const [n, d] of [...prog.types]) if (d.alias) { aliases.set(n, d.alias); prog.types.delete(n); }
  const resolving = new Set<string>();
  const resolveType = (te: TypeExpr): Type => {
    if (te.t === "fn") return Fn(te.params.map(resolveType), resolveType(te.ret));
    if (te.t === "tuple") return { k: "Tuple", ts: te.ts.map(resolveType) };
    if (te.t === "record") {
      const fs = te.fields.map(([f, ft]) => [f, resolveType(ft)] as [string, Type]);
      const key = fs.map(([f]) => f).sort().join(",");
      // prefer a declared record with the same field names and types
      for (const [n, m] of prog.records) {
        if ([...m.keys()].sort().join(",") === key && fs.every(([f, t]) => show(m.get(f)!) === show(t))) return { k: "Named", name: n };
      }
      const name = "{" + [...fs].sort((a, b) => a[0] < b[0] ? -1 : 1).map(([f, t]) => `${f}: ${show(t)}`).join(", ") + "}";
      if (!prog.records.has(name)) {
        prog.records.set(name, new Map(fs));
        prog.types.set(name, { d: "type", name, record: te.fields, pos: te.pos });
        anonRecords.add(name);
      }
      return { k: "Named", name };
    }
    const n = te.name, args = te.args;
    const arity = (k: number) => {
      if (args.length !== k) throw new VowError("E202", te.pos, `${n} takes ${k} type argument${k === 1 ? "" : "s"}`, k ? `write ${n}[${k === 1 ? "T" : "K, V"}]` : `write ${n}`);
    };
    switch (n) {
      case "Int": arity(0); return INT;
      case "Bool": arity(0); return BOOL;
      case "Str": arity(0); return STR;
      case "Unit": arity(0); return UNIT;
      case "List": arity(1); return List(resolveType(args[0]));
      case "Opt": arity(1); return Opt(resolveType(args[0]));
      case "Map": {
        arity(2);
        const k = resolveType(args[0]);
        if (!["Int", "Str"].includes(k.k)) throw new VowError("E203", te.pos, "Map keys must be Int or Str", "use Int or Str keys");
        return MapT(k, resolveType(args[1]));
      }
    }
    if (prog.types.has(n)) { arity(0); return { k: "Named", name: n }; }
    if (aliases.has(n)) {
      arity(0);
      if (resolving.has(n)) throw new VowError("E208", te.pos, `type alias '${n}' refers to itself`, "use a union or record type for recursive data");
      resolving.add(n);
      try { return resolveType(aliases.get(n)!); } finally { resolving.delete(n); }
    }
    const alias: Record<string, string> = { int: "Int", i64: "Int", i32: "Int", string: "Str", String: "Str", str: "Str",
      bool: "Bool", Vec: "List", Array: "List", HashMap: "Map", Dict: "Map", Option: "Opt", Optional: "Opt" };
    throw new VowError("E204", te.pos, `unknown type '${n}'`, alias[n] ? `did you mean ${alias[n]}?` : "built-in types: Int Bool Str List[T] Map[K, V] Opt[T]");
  };
  const recordFields = prog.records;
  for (const d of [...prog.types.values()]) {
    if (anonRecords.has(d.name)) continue;
    if (d.record) {
      const m = new Map<string, Type>();
      for (const [f, te] of d.record) m.set(f, resolveType(te));
      recordFields.set(d.name, m);
    } else {
      d.union!.forEach((v, idx) => {
        if (prog.ctors.has(v.name) || v.name === "Some" || v.name === "None") {
          throw new VowError("E205", d.pos, `constructor '${v.name}' is already defined`, "constructor names must be unique");
        }
        prog.ctors.set(v.name, { type: d.name, args: v.args.map(resolveType), idx });
      });
    }
  }

  // ---- collect function signatures
  for (const d of decls) {
    if (d.d !== "fn") continue;
    if (prog.fns.has(d.name)) {
      throw new VowError("E206", d.pos, `function '${d.name}' is already defined`, "rename it");
    }
    // v0.1: a user function may shadow a built-in of the same name
    prog.fns.set(d.name, { params: d.params.map((p) => resolveType(p.type)), ret: d.ret ? resolveType(d.ret) : UNIT, io: d.io, decl: d });
  }
  const main = prog.fns.get("main");
  if (!main) errors.push(new VowError("E207", null, "missing fn main() io", "add: fn main() io { ... }"));
  else if (!main.io || main.params.length) errors.push(new VowError("E207", main.decl!.pos, "main must be declared as fn main() io with no parameters", "write fn main() io { ... }"));

  // ---- unification
  const occurs = (v: Type, t: Type): boolean => {
    t = prune(t);
    if (t === v) return true;
    switch (t.k) {
      case "List": case "Opt": return occurs(v, t.t);
      case "Map": return occurs(v, t.key) || occurs(v, t.val);
      case "Fn": return t.params.some((p) => occurs(v, p)) || occurs(v, t.ret);
      case "Tuple": return t.ts.some((p) => occurs(v, p));
    }
    return false;
  };
  const unify = (a: Type, b: Type, pos: Pos, ctx: string): void => {
    a = prune(a);
    b = prune(b);
    if (a === b) return;
    const fail = () => {
      throw new VowError("E210", pos, `type mismatch${ctx ? " in " + ctx : ""}: expected ${show(b)}, found ${show(a)}`,
        mismatchHint(a, b));
    };
    if (a.k === "Var" || b.k === "Var") {
      const [v, t] = a.k === "Var" ? [a, b] : [b, a] as [Type & { k: "Var" }, Type];
      if (v.k !== "Var") return;
      if (occurs(v, t)) fail();
      if (t.k === "Var") {
        if (v.cls && t.cls && v.cls !== t.cls) {
          // keep the stricter class: both must hold; approximate by checking later
          deferred.push({ t, cls: v.cls, pos });
        } else if (v.cls && !t.cls) t.cls = v.cls;
        v.ref = t;
        return;
      }
      if (v.cls && !CLASSES[v.cls](t)) {
        throw new VowError("E211", pos, `${show(t)} cannot be used here${ctx ? " (" + ctx + ")" : ""}`, classHint(v.cls));
      }
      v.ref = t;
      return;
    }
    if (a.k !== b.k) fail();
    switch (a.k) {
      case "List": case "Opt": unify(a.t, (b as typeof a).t, pos, ctx); return;
      case "Map": unify(a.key, (b as typeof a).key, pos, ctx); unify(a.val, (b as typeof a).val, pos, ctx); return;
      case "Named": if (a.name !== (b as typeof a).name) fail(); return;
      case "Tuple": {
        const bt = b as typeof a;
        if (a.ts.length !== bt.ts.length) fail();
        a.ts.forEach((p, i) => unify(p, bt.ts[i], pos, ctx));
        return;
      }
      case "Fn": {
        const bf = b as typeof a;
        if (a.params.length !== bf.params.length) fail();
        a.params.forEach((p, i) => unify(p, bf.params[i], pos, ctx));
        unify(a.ret, bf.ret, pos, ctx);
        return;
      }
    }
  };
  const mismatchHint = (found: Type, expected: Type): string | undefined => {
    if (expected.k === "Str" && found.k === "Int") return "convert with str(x)";
    if (expected.k === "Int" && found.k === "Str") return "parse with parse_int(s), which returns Opt[Int]";
    if (found.k === "Opt") return "unwrap the Opt with match, unwrap_or(o, default) or is_some(o)";
    if (expected.k === "Opt") return "wrap the value as Some(x)";
    if (["Int", "Str", "Bool"].includes(expected.k) && ["Int", "Str", "Bool"].includes(found.k)) {
      return "a List holds one type; for mixed values such as a sort key use a tuple: (a, b)";
    }
    return undefined;
  };
  const classHint = (cls: string) => ({
    Addable: "`+` works on Int, Str and List", Ordered: "comparison works on Int, Str and tuples of them",
    Sized: "len/slice work on List, Str and Map", Key: "Map keys are Int or Str",
    SortKey: "sort keys are Int, Str, a tuple or a List of them", Showable: "str/print take Int, Str or Bool; build text for other values",
    Iterable: "for loops iterate over a List, Str or Map",
  } as Record<string, string>)[cls];
  let deferred: { t: Type; cls: string; pos: Pos }[] = [];
  const requireClass = (t: Type, cls: string, pos: Pos, what: string) => {
    const r = prune(t);
    if (r.k === "Var") { deferred.push({ t, cls, pos }); return; }
    if (!CLASSES[cls](r)) throw new VowError("E211", pos, `${what} cannot be used with ${show(r)}`, classHint(cls));
  };

  // ---- expressions
  interface Scope { vars: Map<string, { t: Type; mut: boolean; param?: boolean }>; parent?: Scope }
  interface Ctx { scope: Scope; io: boolean; ret: Type | null; inLoop: boolean; pure: string | null; fnName: string }
  const lookup = (s: Scope | undefined, n: string): { t: Type; mut: boolean; param?: boolean } | undefined => {
    while (s) { const v = s.vars.get(n); if (v) return v; s = s.parent; }
    return undefined;
  };
  const record = (x: Expr, t: Type) => { prog.exprTypes.set(x, t); return t; };

  const callEffect = (name: string, ctx: Ctx, pos: Pos) => {
    const isIo = IO_BUILTINS.has(name) || prog.fns.get(name)?.io;
    if (isIo && !ctx.io) {
      throw new VowError("E301", pos, `'${name}' does I/O but is called from ${ctx.pure ?? `pure function '${ctx.fnName}'`}`,
        ctx.pure ? "contracts, laws and examples may only call pure functions" :
          `mark '${ctx.fnName}' as io (fn ${ctx.fnName}(...) io), or move the I/O into main`);
    }
  };

  function expr(x: Expr, ctx: Ctx, expected?: Type): Type {
    switch (x.e) {
      case "int": return record(x, INT);
      case "str": return record(x, STR);
      case "bool": return record(x, BOOL);
      case "name": {
        const v = lookup(ctx.scope, x.name);
        if (v) return record(x, v.t);
        if (x.name === "None") return record(x, Opt(fresh()));
        const c = prog.ctors.get(x.name);
        if (c) {
          if (c.args.length) throw new VowError("E220", x.pos, `constructor ${x.name} takes ${c.args.length} argument(s)`, `write ${x.name}(...)`);
          return record(x, { k: "Named", name: c.type });
        }
        const f = prog.fns.get(x.name);
        if (f) {
          if (f.io && !ctx.io) callEffect(x.name, ctx, x.pos);
          return record(x, Fn(f.params, f.ret));
        }
        if (BUILTINS.includes(x.name)) {
          const s = builtinSig(x.name)!;
          return record(x, Fn(s.params, s.ret));
        }
        if (x.name === "result" && ctx.pure === "an ensures clause") throw new VowError("E221", x.pos, "`result` is only available in ensures");
        throw new VowError("E222", x.pos, `unknown name '${x.name}'`, COMMON_MISTAKES[x.name] ?? suggest(x.name, ctx));
      }
      case "list": {
        const el = expected && prune(expected).k === "List" ? (prune(expected) as { t: Type }).t : fresh();
        for (const it of x.items) unify(expr(it, ctx, el), el, it.pos, "list element");
        return record(x, List(el));
      }
      case "emptymap": {
        const e = expected ? prune(expected) : null;
        if (e && e.k === "Named" && recordFields.get(e.name)?.size === 0) return record(x, e);
        const t = e && e.k === "Map" ? e : MapT(fresh("Key"), fresh());
        return record(x, t);
      }
      case "maplit": {
        const e = expected ? prune(expected) : null;
        const t = (e && e.k === "Map" ? e : MapT(fresh("Key"), fresh())) as Type & { k: "Map" };
        for (const [k, v] of x.entries) {
          unify(expr(k, ctx, t.key), t.key, k.pos, "map key");
          unify(expr(v, ctx, t.val), t.val, v.pos, "map value");
        }
        requireClass(t.key, "Key", x.pos, "map key");
        return record(x, t);
      }
      case "tuple": {
        const e = expected ? prune(expected) : null;
        const ts = x.items.map((it, i) => expr(it, ctx, e && e.k === "Tuple" ? e.ts[i] : undefined));
        return record(x, { k: "Tuple", ts });
      }
      case "tupidx": {
        const ot = prune(expr(x.obj, ctx));
        if (ot.k === "Tuple") {
          if (x.i >= ot.ts.length) throw new VowError("E228", x.pos, `tuple ${show(ot)} has no element .${x.i}`, `elements are .0 to .${ot.ts.length - 1}`);
          return record(x, ot.ts[x.i]);
        }
        if (ot.k === "Var") throw new VowError("E226", x.pos, `cannot infer the type before '.${x.i}'`, "annotate the variable's type");
        throw new VowError("E228", x.pos, `.${x.i} needs a tuple, found ${show(ot)}`);
      }
      case "block": {
        const t = expected ?? fresh();
        branchValue(x.body, ctx, t, x.pos);
        return record(x, t);
      }
      case "record": {
        const names = x.fields.map((f) => f[0]).sort().join(",");
        let tname: string | undefined;
        const e = expected ? prune(expected) : null;
        if (e && e.k === "Named" && recordFields.has(e.name)) tname = e.name;
        else {
          const cands = [...recordFields.entries()].filter(([, fs]) => [...fs.keys()].sort().join(",") === names);
          if (cands.length === 0) {
            throw new VowError("E223", x.pos, `no record type has exactly the fields {${names}}`,
              `declare it: type Name = {${x.fields.map((f) => f[0] + ": T").join(", ")}}`);
          }
          const declared = cands.filter(([n]) => !anonRecords.has(n));
          if (declared.length > 1 || (declared.length === 0 && cands.length > 1)) throw new VowError("E224", x.pos, `several record types have fields {${names}}`, "annotate: let r: TypeName = {...}");
          tname = (declared[0] ?? cands[0])[0];
        }
        const fs = recordFields.get(tname)!;
        if ([...fs.keys()].sort().join(",") !== names) {
          throw new VowError("E223", x.pos, `record ${tname} has fields {${[...fs.keys()].join(", ")}}`, "give every field exactly once");
        }
        for (const [f, fx] of x.fields) unify(expr(fx, ctx, fs.get(f)), fs.get(f)!, fx.pos, `field ${f}`);
        return record(x, { k: "Named", name: tname });
      }
      case "field": {
        const ot = prune(expr(x.obj, ctx));
        if (ot.k === "Named" && recordFields.has(ot.name)) {
          const ft = recordFields.get(ot.name)!.get(x.name);
          if (!ft) throw new VowError("E225", x.pos, `${ot.name} has no field '${x.name}'`, `fields: ${[...recordFields.get(ot.name)!.keys()].join(", ")}`);
          return record(x, ft);
        }
        if (ot.k === "Var") throw new VowError("E226", x.pos, `cannot infer the type before '.${x.name}'`, "annotate the variable's type");
        const hint = x.name === "length" || x.name === "len" ? "use len(x)" : `only records have fields; ${show(ot)} does not`;
        throw new VowError("E225", x.pos, `${show(ot)} has no field '${x.name}'`, hint);
      }
      case "index": {
        const ot = prune(expr(x.obj, ctx));
        if (ot.k === "List") { unify(expr(x.idx, ctx, INT), INT, x.idx.pos, "list index"); return record(x, ot.t); }
        if (ot.k === "Str") { unify(expr(x.idx, ctx, INT), INT, x.idx.pos, "string index"); return record(x, STR); }
        if (ot.k === "Map") { unify(expr(x.idx, ctx, ot.key), ot.key, x.idx.pos, "map key"); return record(x, ot.val); }
        if (ot.k === "Var") throw new VowError("E226", x.pos, "cannot infer the type of the indexed value", "annotate the variable's type");
        throw new VowError("E227", x.pos, `cannot index ${show(ot)}`, "only List, Str and Map can be indexed");
      }
      case "un": {
        if (x.op === "-") { unify(expr(x.x, ctx, INT), INT, x.pos, "unary -"); return record(x, INT); }
        unify(expr(x.x, ctx, BOOL), BOOL, x.pos, "not");
        return record(x, BOOL);
      }
      case "bin": {
        const op = x.op;
        if (op === "/" || op === "%") {
          throw new VowError("E230", x.pos, `'${op}' is not defined on Int`,
            op === "/" ? "use quot(a, b) to truncate toward zero or fdiv(a, b) to floor" :
              "use rem(a, b) (sign of a) or fmod(a, b) (sign of b)");
        }
        if (op === "and" || op === "or") {
          unify(expr(x.l, ctx, BOOL), BOOL, x.l.pos, `'${op}'`);
          unify(expr(x.r, ctx, BOOL), BOOL, x.r.pos, `'${op}'`);
          return record(x, BOOL);
        }
        const lt = expr(x.l, ctx);
        const rt = expr(x.r, ctx, lt);
        unify(rt, lt, x.r.pos, `'${op}'`);
        if (op === "==" || op === "!=") return record(x, BOOL);
        if (["<", "<=", ">", ">="].includes(op)) { requireClass(lt, "Ordered", x.pos, `'${op}'`); return record(x, BOOL); }
        if (op === "+") { requireClass(lt, "Addable", x.pos, "'+'"); return record(x, lt); }
        unify(lt, INT, x.pos, `'${op}'`);
        return record(x, INT);
      }
      case "lambda": {
        const exp = expected ? prune(expected) : null;
        const ps: Type[] = x.params.map((p, i) => p.type ? resolveType(p.type) : (exp && exp.k === "Fn" && exp.params[i]) || fresh());
        const ret = x.ret ? resolveType(x.ret) : (exp && exp.k === "Fn" ? exp.ret : fresh());
        const scope: Scope = { vars: new Map(), parent: ctx.scope };
        x.params.forEach((p, i) => scope.vars.set(p.name, { t: ps[i], mut: false }));
        const inner: Ctx = { ...ctx, scope, ret, inLoop: false };
        if (Array.isArray(x.body)) {
          implicitReturn(x.body, ret);
          block(x.body, inner);
          if (prune(ret).k !== "Unit" && !alwaysReturns(x.body)) {
            throw new VowError("E240", x.pos, "lambda body may finish without returning a value", "end the block with return e");
          }
        } else unify(expr(x.body, inner, ret), ret, x.body.pos, "lambda result");
        return record(x, Fn(ps, ret));
      }
      case "if": {
        unify(expr(x.cond, ctx, BOOL), BOOL, x.cond.pos, "if condition");
        if (!x.els.length) throw new VowError("E241", x.pos, "an if expression needs an else branch", "add else { ... }");
        const t = expected ?? fresh();
        branchValue(x.then, ctx, t, x.pos);
        branchValue(x.els, ctx, t, x.pos);
        return record(x, t);
      }
      case "match": {
        const t = expected ?? fresh();
        matchCheck(x.subj, x.arms, ctx, (body, scope) => branchValue(body, { ...ctx, scope }, t, x.pos), x.pos);
        return record(x, t);
      }
      case "call": return record(x, call(x, ctx, expected));
    }
  }

  function branchValue(body: Stmt[], ctx: Ctx, t: Type, pos: Pos) {
    const scope: Scope = { vars: new Map(), parent: ctx.scope };
    const inner = { ...ctx, scope };
    if (!body.length) throw new VowError("E242", pos, "empty branch in an expression", "give the branch a value");
    for (const s of body.slice(0, -1)) stmt(s, inner);
    const last = body[body.length - 1];
    if (last.s === "expr") unify(expr(last.x, inner, t), t, last.pos, "branch value");
    else if (last.s === "if" && last.els.length) {
      unify(expr({ e: "if", cond: last.cond, then: last.then, els: last.els, pos: last.pos }, inner, t), t, last.pos, "branch value");
    } else if (last.s === "return" || (last.s === "expr")) stmt(last, inner);
    else {
      stmt(last, inner);
      if (!(last.s === "return" || last.s === "break" || last.s === "continue")) {
        throw new VowError("E242", last.pos, "this branch must end with a value", "end the branch with an expression");
      }
    }
  }

  function call(x: Expr & { e: "call" }, ctx: Ctx, expected?: Type): Type {
    if (x.fn.e === "name") {
      const name = x.fn.name;
      const local = lookup(ctx.scope, name);
      if (!local) {
        if (name === "Some") {
          if (x.args.length !== 1) throw new VowError("E220", x.pos, "Some takes one argument");
          const exp = expected ? prune(expected) : null;
          const inner = exp && exp.k === "Opt" ? exp.t : fresh();
          unify(expr(x.args[0], ctx, inner), inner, x.args[0].pos, "Some");
          return Opt(inner);
        }
        const c = prog.ctors.get(name);
        if (c) {
          if (x.args.length !== c.args.length) {
            throw new VowError("E220", x.pos, `constructor ${name} takes ${c.args.length} argument(s), got ${x.args.length}`);
          }
          x.args.forEach((a, i) => unify(expr(a, ctx, c.args[i]), c.args[i], a.pos, `argument ${i + 1} of ${name}`));
          return { k: "Named", name: c.type };
        }
        const f = prog.fns.get(name);
        const b = !f && BUILTINS.includes(name) ? builtinSig(name) : null;
        if (f || b) {
          callEffect(name, ctx, x.pos);
          const sig = f ?? b!;
          if (x.args.length !== sig.params.length) {
            throw new VowError("E250", x.pos, `'${name}' takes ${sig.params.length} argument(s), got ${x.args.length}`,
              f ? `signature: ${name}(${f.decl!.params.map((p) => p.name + ": " + show(resolveType(p.type))).join(", ")})` : builtinUsage(name));
          }
          // check non-lambda args first so lambda params get inferred types
          const order = x.args.map((a, i) => i).sort((i, j) => Number(x.args[i].e === "lambda") - Number(x.args[j].e === "lambda"));
          for (const i of order) {
            const a = x.args[i];
            unify(expr(a, ctx, sig.params[i]), sig.params[i], a.pos, `argument ${i + 1} of ${name}`);
          }
          if (["push", "pop", "insert", "remove_at", "delete"].includes(name)) mutTarget(x.args[0], ctx, name);
          if (name === "fail") return expected ?? fresh();
          return sig.ret;
        }
        throw new VowError("E222", x.fn.pos, `unknown function '${name}'`, COMMON_MISTAKES[name] ?? suggest(name, ctx));
      }
    }
    const ft = prune(expr(x.fn, ctx));
    if (ft.k !== "Fn") throw new VowError("E251", x.pos, `${show(ft)} is not a function`);
    if (ft.params.length !== x.args.length) throw new VowError("E250", x.pos, `function takes ${ft.params.length} argument(s), got ${x.args.length}`);
    x.args.forEach((a, i) => unify(expr(a, ctx, ft.params[i]), ft.params[i], a.pos, `argument ${i + 1}`));
    return ft.ret;
  }

  const builtinUsage = (n: string) => {
    const s = builtinSig(n)!;
    return `usage: ${n}(${s.params.map(show).join(", ")}) -> ${show(s.ret)}`;
  };
  const suggest = (name: string, ctx: Ctx): string | undefined => {
    const pool = [...BUILTINS, ...prog.fns.keys(), ...collectVars(ctx.scope)];
    let best: string | undefined, bd = 3;
    for (const c of pool) { const d = lev(name, c); if (d < bd) { bd = d; best = c; } }
    return best ? `did you mean '${best}'?` : undefined;
  };
  const collectVars = (s: Scope | undefined): string[] => {
    const out: string[] = [];
    while (s) { out.push(...s.vars.keys()); s = s.parent; }
    return out;
  };

  function mutTarget(x: Expr, ctx: Ctx, what: string) {
    if (x.e === "name") {
      const v = lookup(ctx.scope, x.name);
      // v0.1: changing the contents of a local `let` is allowed (only rebinding is not);
      // changing a parameter's contents still needs `var` in the signature
      if (v && !v.mut && v.param) {
        const isParam = ctx.fnName && prog.fns.get(ctx.fnName)?.decl?.params.some((p) => p.name === x.name);
        throw new VowError("E260", x.pos, `${what === "assignment" ? "assignment" : `'${what}'`} changes '${x.name}', which is ${isParam ? "a parameter not declared var" : "declared with let"}`,
          isParam ? `declare the parameter as var to let this function change the caller's value: fn ${ctx.fnName}(var ${x.name}: ...)` : `declare it with var ${x.name} = ...`);
      }
    } else if (x.e === "field" || x.e === "index") mutTarget(x.obj, ctx, what);
  }

  function matchCheck(subj: Expr, arms: { pat: Pattern; body: Stmt[]; pos: Pos }[], ctx: Ctx, onBody: (b: Stmt[], scope: Scope) => void, pos: Pos) {
    const st = prune(expr(subj, ctx));
    let ctors: string[] | null = null;
    if (st.k === "Opt") ctors = ["Some", "None"];
    else if (st.k === "Named" && prog.types.get(st.name)?.union) ctors = prog.types.get(st.name)!.union!.map((v) => v.name);
    else if (st.k === "Var") throw new VowError("E226", subj.pos, "cannot infer the type of the matched value", "annotate the variable's type");
    const seen = new Set<string>();
    let wild = false;
    for (const arm of arms) {
      const scope: Scope = { vars: new Map(), parent: ctx.scope };
      const pt = arm.pat;
      if (pt.p === "wild") wild = true;
      else if (pt.p === "lit") {
        if (typeof pt.v === "bigint") unify(st, INT, pt.pos, "match pattern");
        else unify(st, STR, pt.pos, "match pattern");
      } else {
        if (!ctors) throw new VowError("E270", pt.pos, `cannot match ${show(st)} against constructor ${pt.name}`, "match on an Opt or a union type, or use literals and _");
        if (!ctors.includes(pt.name)) throw new VowError("E271", pt.pos, `'${pt.name}' is not a case of ${show(st)}`, `cases: ${ctors.join(", ")}`);
        seen.add(pt.name);
        const args = st.k === "Opt" ? (pt.name === "Some" ? [st.t] : []) : prog.ctors.get(pt.name)!.args;
        if (pt.binds.length !== args.length) {
          throw new VowError("E272", pt.pos, `${pt.name} has ${args.length} field(s), pattern binds ${pt.binds.length}`,
            args.length ? `write ${pt.name}(${args.map((_, i) => "x" + (i + 1)).join(", ")})` : `write ${pt.name}`);
        }
        pt.binds.forEach((b, i) => { if (b !== "_") scope.vars.set(b, { t: args[i], mut: false }); });
      }
      onBody(arm.body, scope);
    }
    if (!wild) {
      if (!ctors) throw new VowError("E273", pos, "match on literals needs a final `_ => ...` arm");
      const missing = ctors.filter((c) => !seen.has(c));
      if (missing.length) throw new VowError("E273", pos, `match does not cover: ${missing.join(", ")}`, `add arms for ${missing.join(", ")} or a final _ => ...`);
    }
  }

  // ---- statements
  function block(stmts: Stmt[], ctx: Ctx) { for (const s of stmts) stmt(s, ctx); }

  function stmt(s: Stmt, ctx: Ctx): void {
    switch (s.s) {
      case "let": {
        if (lookup(ctx.scope, s.name) && ctx.scope.vars.has(s.name)) {
          throw new VowError("E280", s.pos, `'${s.name}' is already declared in this block`, `assign with ${s.name} = ... (declare it with var) or pick a new name`);
        }
        let ann = s.type ? resolveType(s.type) : undefined;
        if (s.rec && s.init.e === "lambda") {
          const lam = s.init;
          ann = Fn(lam.params.map((pp) => pp.type ? resolveType(pp.type) : fresh()), lam.ret ? resolveType(lam.ret) : fresh());
          ctx.scope.vars.set(s.name, { t: ann, mut: false });
        }
        const t = expr(s.init, ctx, ann);
        if (ann) unify(t, ann, s.init.pos, `let ${s.name}`);
        ctx.scope.vars.set(s.name, { t: ann ?? t, mut: s.mut });
        if (s.names) bindTuple(s.names, ann ?? t, ctx.scope, s.pos);
        return;
      }
      case "assign": {
        const tgt = s.target;
        if (tgt.e === "name") {
          const v = lookup(ctx.scope, tgt.name);
          if (!v) throw new VowError("E222", tgt.pos, `unknown name '${tgt.name}'`, `declare it first: var ${tgt.name} = ...`);
          if (!v.mut) throw new VowError("E260", tgt.pos, `cannot assign to '${tgt.name}', declared with let`, `declare it with var ${tgt.name} = ...`);
          record(tgt, v.t);
          unify(expr(s.value, ctx, v.t), v.t, s.value.pos, `assignment to ${tgt.name}`);
        } else {
          if (tgt.e === "index" && prune(expr(tgt.obj, ctx)).k === "Str") {
            throw new VowError("E261", tgt.pos, "strings are immutable", "build a new string, or use a List[Str] of characters");
          }
          const t = expr(tgt, ctx);
          mutTarget(tgt.e === "index" || tgt.e === "field" ? tgt.obj : tgt, ctx, "assignment");
          unify(expr(s.value, ctx, t), t, s.value.pos, "assignment");
        }
        return;
      }
      case "expr": {
        const t = prune(expr(s.x, ctx));
        if (s.x.e !== "call" && s.x.e !== "if" && s.x.e !== "match") {
          throw new VowError("E281", s.pos, "this expression's value is unused", "assign it (let x = ...) or remove it");
        }
        void t;
        return;
      }
      case "if": {
        unify(expr(s.cond, ctx, BOOL), BOOL, s.cond.pos, "if condition");
        block(s.then, { ...ctx, scope: { vars: new Map(), parent: ctx.scope } });
        block(s.els, { ...ctx, scope: { vars: new Map(), parent: ctx.scope } });
        return;
      }
      case "while": {
        unify(expr(s.cond, ctx, BOOL), BOOL, s.cond.pos, "while condition");
        block(s.body, { ...ctx, inLoop: true, scope: { vars: new Map(), parent: ctx.scope } });
        return;
      }
      case "for": {
        const it = prune(expr(s.iter, ctx));
        let el: Type;
        if (it.k === "List") el = it.t;
        else if (it.k === "Str") el = STR;
        else if (it.k === "Map") el = it.key;
        else if (it.k === "Var") throw new VowError("E226", s.iter.pos, "cannot infer what this loop iterates over", "annotate the variable's type");
        else throw new VowError("E211", s.iter.pos, `cannot iterate over ${show(it)}`, "for loops iterate over a List, Str, Map or range(a, b)");
        const scope: Scope = { vars: new Map([[s.name, { t: el, mut: false }]]), parent: ctx.scope };
        if (s.names) bindTuple(s.names, el, scope, s.pos);
        block(s.body, { ...ctx, inLoop: true, scope });
        return;
      }
      case "return": {
        if (ctx.ret === null) throw new VowError("E282", s.pos, "return outside a function");
        if (s.x) unify(expr(s.x, ctx, ctx.ret), ctx.ret, s.x.pos, "return value");
        else if (prune(ctx.ret).k !== "Unit") throw new VowError("E283", s.pos, `return needs a value of type ${show(ctx.ret)}`);
        return;
      }
      case "break": case "continue":
        if (!ctx.inLoop) throw new VowError("E284", s.pos, `'${s.s}' outside a loop`);
        return;
      case "match":
        matchCheck(s.subj, s.arms, ctx, (body, scope) => block(body, { ...ctx, scope }), s.pos);
        return;
    }
  }

  function bindTuple(names: string[], t: Type, scope: Scope, pos: Pos) {
    const r = prune(t);
    if (r.k !== "Tuple") throw new VowError("E229", pos, `cannot unpack ${show(r)} into (${names.join(", ")})`, "only tuples can be unpacked");
    if (r.ts.length !== names.length) throw new VowError("E229", pos, `tuple has ${r.ts.length} elements but ${names.length} names are given`);
    names.forEach((n, i) => scope.vars.set(n, { t: r.ts[i], mut: true }));
  }

  // A final expression statement in a function with a result type is its return value.
  function implicitReturn(body: Stmt[], ret: Type) {
    const last = body[body.length - 1];
    if (!last || prune(ret).k === "Unit") return;
    if (last.s === "match") { last.arms.forEach((a) => implicitReturn(a.body, ret)); return; }
    if (last.s === "if" && last.els.length) { implicitReturn(last.then, ret); implicitReturn(last.els, ret); return; }
    if (last.s !== "expr") return;
    const x = last.x;
    if (x.e === "call" && x.fn.e === "name" && x.fn.name === "fail") return;
    if (x.e === "if" && !x.els.length) return;
    body[body.length - 1] = { s: "return", x, pos: last.pos };
  }

  function alwaysReturns(stmts: Stmt[]): boolean {
    const last = stmts[stmts.length - 1];
    if (!last) return false;
    if (last.s === "return") return true;
    if (last.s === "expr" && last.x.e === "call" && last.x.fn.e === "name" && last.x.fn.name === "fail") return true;
    if (last.s === "if") return last.els.length > 0 && alwaysReturns(last.then) && alwaysReturns(last.els);
    if (last.s === "match") return last.arms.every((a) => alwaysReturns(a.body));
    if (last.s === "while" && last.cond.e === "bool" && last.cond.v && !hasBreak(last.body)) return true;
    return false;
  }
  function hasBreak(stmts: Stmt[]): boolean {
    return stmts.some((s) => s.s === "break" || (s.s === "if" && (hasBreak(s.then) || hasBreak(s.els))) ||
      (s.s === "match" && s.arms.some((a) => hasBreak(a.body))));
  }

  const finishDeferred = () => {
    for (const d of deferred) {
      const r = prune(d.t);
      if (r.k === "Var") continue; // unconstrained: allowed (e.g. empty list never used)
      if (!CLASSES[d.cls](r)) throw new VowError("E211", d.pos, `${show(r)} cannot be used here`, classHint(d.cls));
    }
    deferred = [];
  };

  // ---- check each declaration, collecting errors
  const top: Scope = { vars: new Map() };
  for (const d of decls) {
    try {
      if (d.d === "fn") {
        const sig = prog.fns.get(d.name)!;
        const scope: Scope = { vars: new Map(), parent: top };
        const seen = new Set<string>();
        d.params.forEach((p, i) => {
          if (seen.has(p.name)) throw new VowError("E285", p.pos, `duplicate parameter '${p.name}'`);
          seen.add(p.name);
          scope.vars.set(p.name, { t: sig.params[i], mut: !!p.mut, param: true });
        });
        const pureCtx = (what: string, sc: Scope): Ctx => ({ scope: sc, io: false, ret: null, inLoop: false, pure: what, fnName: d.name });
        for (const r of d.requires) unify(expr(r, pureCtx("a requires clause", scope), BOOL), BOOL, r.pos, "requires");
        if (d.ensures.length) {
          const es: Scope = { vars: new Map([["result", { t: sig.ret, mut: false }]]), parent: scope };
          for (const e of d.ensures) unify(expr(e, pureCtx("an ensures clause", es), BOOL), BOOL, e.pos, "ensures");
        }
        if (d.refines) {
          const g = prog.fns.get(d.refines);
          if (!g) throw new VowError("E290", d.pos, `refines: unknown function '${d.refines}'`);
          if (g.io || d.io) throw new VowError("E291", d.pos, "refines only works between pure functions");
          unify(Fn(g.params, g.ret), Fn(sig.params, sig.ret), d.pos, `refines ${d.refines}`);
        }
        const ctx: Ctx = { scope: { vars: new Map(), parent: scope }, io: d.io, ret: sig.ret, inLoop: false, pure: null, fnName: d.name };
        implicitReturn(d.body, sig.ret);
        block(d.body, ctx);
        if (sig.ret.k !== "Unit" && !alwaysReturns(d.body)) {
          throw new VowError("E286", d.pos, `function '${d.name}' may reach the end without returning a ${show(sig.ret)}`,
            "add a return (or fail(\"...\")) on every path");
        }
        if ((d.requires.length || d.ensures.length || d.refines) && !d.io) prog.lawParams.set(d, sig.params);
        finishDeferred();
      } else if (d.d === "law") {
        const scope: Scope = { vars: new Map(), parent: top };
        const ps = d.params.map((p) => resolveType(p.type));
        d.params.forEach((p, i) => scope.vars.set(p.name, { t: ps[i], mut: false }));
        const ctx: Ctx = { scope, io: false, ret: null, inLoop: false, pure: `law '${d.name}'`, fnName: d.name };
        for (const r of d.requires) unify(expr(r, ctx, BOOL), BOOL, r.pos, "law requires");
        unify(expr(d.body, ctx, BOOL), BOOL, d.body.pos, `law ${d.name}`);
        for (const t of ps) if (t.k === "Fn") throw new VowError("E292", d.pos, "law parameters cannot be functions");
        prog.lawParams.set(d, ps);
        finishDeferred();
      } else if (d.d === "example") {
        const ctx: Ctx = { scope: top, io: false, ret: null, inLoop: false, pure: "an example", fnName: "example" };
        unify(expr(d.x, ctx, BOOL), BOOL, d.x.pos, "example (must be a Bool, e.g. f(1) == 2)");
        finishDeferred();
      }
    } catch (e) {
      if (e instanceof VowError) { errors.push(e); deferred = []; } else throw e;
    }
  }
  const laws = decls.filter((d) => d.d === "law").map((d) => (d as LawDecl).name);
  const dupLaw = laws.find((n, i) => laws.indexOf(n) !== i);
  if (dupLaw) errors.push(new VowError("E293", null, `law '${dupLaw}' is defined twice`, "rename one"));
  if (errors.length) throw new AggregateError(errors);
  return prog;
}

function lev(a: string, b: string): number {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) {
    for (let j = 1; j <= b.length; j++) {
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    }
  }
  return d[a.length][b.length];
}

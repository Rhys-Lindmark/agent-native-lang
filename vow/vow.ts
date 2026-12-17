// Vow CLI: vow check|build|run <file.vow> [-o out.js] [--json]
import { parse, VowError } from "./src/syntax.ts";
import { check } from "./src/check.ts";
import { generate } from "./src/codegen.ts";

const RUNTIME = await Deno.readTextFile(new URL("./src/runtime.js", import.meta.url));
const FUEL = 2_000_000; // loop iterations allowed per law/example evaluation
const TRIES = 300; // generated inputs per law

interface Diag { code: string; line: number | null; col: number | null; message: string; fix?: string; detail?: string }

function toDiag(e: unknown): Diag {
  if (e instanceof VowError) return { code: e.code, line: e.pos?.line ?? null, col: e.pos?.col ?? null, message: e.message, fix: e.fix, detail: e.extra };
  if (e && typeof e === "object" && "code" in e && "message" in e) {
    const r = e as { code: string; message: string; line?: number };
    return { code: r.code, line: r.line ?? null, col: null, message: r.message };
  }
  return { code: "E999", line: null, col: null, message: String(e) };
}

function format(file: string, d: Diag): string {
  const where = d.line ? ` at ${file}:${d.line}${d.col ? ":" + d.col : ""}` : "";
  return `error[${d.code}]${where}: ${d.message}` + (d.detail ? "\n  " + d.detail.replaceAll("\n", "\n  ") : "") +
    (d.fix ? `\n  fix: ${d.fix}` : "");
}

function compile(src: string, mode: "run" | "check") {
  const decls = parse(src);
  const prog = check(decls);
  return RUNTIME + "\n" + generate(prog, src, mode, Deno.args.includes("--no-contracts"));
}

// ------------------------------------------------------------ generators
type TD = { k: string; t?: TD; key?: TD; val?: TD; name?: string; ts?: TD[] };
type Types = Record<string, { record?: [string, TD][]; union?: { name: string; args: TD[] }[] }>;

function rng(seed: string) {
  let h = 2166136261;
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  let s = h >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// deno-lint-ignore no-explicit-any
type R_ = any;

function makeGen(types: Types, R: R_, rand: () => number) {
  const pick = <T>(xs: T[]) => xs[Math.floor(rand() * xs.length)];
  const INT_EDGE = [0n, 1n, -1n, 2n, -2n, 3n, 10n, -10n];
  const STR_EDGE = ["", "a", "b", "ab", "aa", "aab", "abc", "A", " ", "a b", "0", "-1", "12"];
  const LETTERS = "aaabbcAZ";
  const MIXED = "aab Z0-1,.\n";
  // deno-lint-ignore no-explicit-any
  const gen = (t: TD, size: number, depth = 0): any => {
    switch (t.k) {
      case "Int": {
        const r = rand();
        if (r < 0.3) return pick(INT_EDGE);
        if (r < 0.65) return BigInt(Math.floor(rand() * 7) - 3);
        if (r < 0.93) return BigInt(Math.floor((rand() * 2 - 1) * (size + 2)));
        return BigInt(Math.floor((rand() * 2 - 1) * 1e6)) * (rand() < 0.5 ? 1n : 10n ** 12n);
      }
      case "Bool": return rand() < 0.5;
      case "Str": {
        if (rand() < 0.3) return pick(STR_EDGE);
        const n = Math.floor(rand() * (Math.min(size, 10) + 1));
        const alpha = rand() < 0.6 ? LETTERS : MIXED;
        let s = "";
        for (let i = 0; i < n; i++) s += alpha[Math.floor(rand() * alpha.length)];
        return s;
      }
      case "List": {
        const n = depth > 2 ? Math.floor(rand() * 2) : Math.floor(rand() * (Math.min(size, 8) + 1));
        return Array.from({ length: n }, () => gen(t.t!, size, depth + 1));
      }
      case "Map": {
        const m = new Map();
        const n = Math.floor(rand() * (Math.min(size, 5) + 1));
        for (let i = 0; i < n; i++) m.set(gen(t.key!, size, depth + 1), gen(t.val!, size, depth + 1));
        return m;
      }
      case "Opt": return rand() < 0.3 ? R.None : R.Some(gen(t.t!, size, depth + 1));
      case "Named": {
        const d = types[t.name!];
        if (d.record) return Object.fromEntries(d.record.map(([f, ft]) => [f, gen(ft, size, depth + 1)]));
        const vs = depth > 3 ? d.union!.filter((v) => v.args.every((a) => a.k !== "Named" || a.name !== t.name)) : d.union!;
        const v = pick(vs.length ? vs : d.union!);
        return { $: v.name, v: v.args.map((a) => gen(a, size, depth + 1)) };
      }
      case "Unit": return undefined;
      case "Tuple": return t.ts!.map((x) => gen(x, size, depth + 1));
    }
    throw new Error("cannot generate " + t.k);
  };
  return gen;
}

// deno-lint-ignore no-explicit-any
function shrinkValue(t: TD, v: any, types: Types): any[] {
  const out = [];
  if (t.k === "Int") {
    if (v !== 0n) out.push(0n);
    if (v < 0n) out.push(-v);
    if (v > 1n || v < -1n) out.push(v / 2n);
    if (v > 0n) out.push(v - 1n); else if (v < 0n) out.push(v + 1n);
  } else if (t.k === "Str") {
    for (let i = 0; i < v.length; i++) out.push(v.slice(0, i) + v.slice(i + 1));
    for (let i = 0; i < v.length; i++) if (v[i] !== "a") out.push(v.slice(0, i) + "a" + v.slice(i + 1));
  } else if (t.k === "List") {
    for (let i = 0; i < v.length; i++) out.push([...v.slice(0, i), ...v.slice(i + 1)]);
    for (let i = 0; i < v.length; i++) for (const s of shrinkValue(t.t!, v[i], types)) out.push([...v.slice(0, i), s, ...v.slice(i + 1)]);
  } else if (t.k === "Tuple") {
    t.ts!.forEach((et, i) => { for (const s of shrinkValue(et, v[i], types)) out.push(v.map((x: unknown, j: number) => (j === i ? s : x))); });
  } else if (t.k === "Named" && types[t.name!].record) {
    for (const [f, ft] of types[t.name!].record!) for (const s of shrinkValue(ft, v[f], types)) out.push({ ...v, [f]: s });
  } else if (t.k === "Opt" && v.$ === "Some") {
    out.push({ $: "None", v: [] });
    for (const s of shrinkValue(t.t!, v.v[0], types)) out.push({ $: "Some", v: [s] });
  }
  return out;
}

// deno-lint-ignore no-explicit-any
function clone(x: any): any {
  if (Array.isArray(x)) return x.map(clone);
  if (x instanceof Map) return new Map([...x].map(([k, v]) => [k, clone(v)]));
  if (x && typeof x === "object") return Object.fromEntries(Object.entries(x).map(([k, v]) => [k, clone(v)]));
  return x;
}

// deno-lint-ignore no-explicit-any
async function runChecks(js: string, file: string): Promise<{ diags: Diag[]; stats: any }> {
  const dir = await Deno.makeTempDir({ prefix: "vow-check-" });
  const path = `${dir}/check.mjs`;
  await Deno.writeTextFile(path, js);
  // deno-lint-ignore no-explicit-any
  const mod: any = await import("file://" + path);
  await Deno.remove(dir, { recursive: true });
  const R = mod.R;
  const diags: Diag[] = [];
  const stats = { examples: 0, laws: 0, contracts: 0, inputs: 0 };
  const describeErr = (e: unknown) => {
    if (e instanceof R.VowRuntimeError) return `runtime error[${e.code}]${e.line ? " at line " + e.line : ""}: ${e.message}`;
    if (e instanceof RangeError) return "recursion too deep (stack overflow)";
    return String(e);
  };
  for (const ex of mod.__examples) {
    stats.examples++;
    R.setFuel(FUEL);
    try {
      if (ex.fn() !== true) diags.push({ code: "E500", line: ex.line, col: null, message: `example is false: ${ex.src.replace(/^example\s+/, "")}`, fix: "fix the code, or the example if it is wrong" });
    } catch (e) {
      diags.push({ code: "E500", line: ex.line, col: null, message: `example crashed: ${ex.src.replace(/^example\s+/, "")}`, detail: describeErr(e) });
    }
  }
  for (const law of mod.__laws) {
    if (law.kind === "law") stats.laws++; else stats.contracts++;
    const rand = rng(law.name);
    const gen = makeGen(mod.__types, R, rand);
    // deno-lint-ignore no-explicit-any
    const evalCase = (args: any[]): { ok: boolean; skip?: boolean; err?: string } => {
      R.setFuel(FUEL);
      try {
        if (!law.req(...args.map(clone))) return { ok: true, skip: true };
      } catch (_e) {
        return { ok: true, skip: true };
      }
      R.setFuel(FUEL);
      try {
        return { ok: law.body(...args.map(clone)) === true };
      } catch (e) {
        return { ok: false, err: describeErr(e) };
      }
    };
    let accepted = 0;
    // deno-lint-ignore no-explicit-any
    let failing: any[] | null = null;
    let failErr: string | undefined;
    for (let i = 0; i < TRIES * 4 && accepted < TRIES; i++) {
      const size = 1 + Math.floor(i / 25);
      const args = law.types.map((t: TD) => gen(t, size));
      const r = evalCase(args);
      if (r.skip) continue;
      accepted++;
      stats.inputs++;
      if (!r.ok) { failing = args; failErr = r.err; break; }
    }
    if (!failing) {
      if (accepted === 0 && law.params.length) {
        diags.push({ code: "E503", line: law.line, col: null, message: `${law.kind} ${law.name}: no generated input satisfied its requires, so it was never tested`, fix: "loosen the requires clause, or test with examples instead" });
      }
      continue;
    }
    // shrink
    for (let step = 0, improved = true; improved && step < 400; step++) {
      improved = false;
      for (let p = 0; p < failing.length && !improved; p++) {
        for (const cand of shrinkValue(law.types[p], failing[p], mod.__types)) {
          const args = [...failing];
          args[p] = cand;
          const r = evalCase(args);
          if (!r.skip && !r.ok) { failing = args; failErr = r.err; improved = true; break; }
        }
      }
    }
    const shown = law.params.map((n: string, i: number) => `${n} = ${R.repr(failing![i])}`).join(", ");
    let detail = `counterexample: ${shown || "(no inputs)"}`;
    if (failErr) detail += `\n${failErr}`;
    else if (law.lhs) {
      try {
        R.setFuel(FUEL);
        const l = law.lhs(...failing.map(clone));
        R.setFuel(FUEL);
        const r = law.rhs(...failing.map(clone));
        detail += `\n${law.lsrc} = ${R.repr(l)}\n${law.rsrc} = ${R.repr(r)}`;
      } catch (_e) { /* ignore */ }
    }
    const what = law.kind === "law" ? `law ${law.name} failed` :
      law.kind === "refines" ? `${law.name} does not match the function it refines` :
      `${law.name} breaks its contract`;
    diags.push({
      code: law.kind === "law" ? "E501" : law.kind === "refines" ? "E502" : "E504", line: law.line, col: null, message: what, detail,
      fix: law.kind === "contract" ? `make ${law.name} handle this input, or add a requires clause that excludes it` :
        "fix the code (or the law, if the law is wrong)",
    });
  }
  return { diags, stats };
}

// ------------------------------------------------------------------- CLI
const [cmd, file, ...rest] = Deno.args;
const json = rest.includes("--json");
if (!cmd || !file || !["check", "build", "run"].includes(cmd)) {
  console.error("usage: vow check|build|run <file.vow> [-o out.js] [--json]");
  Deno.exit(2);
}
const src = await Deno.readTextFile(file);
const name = file.split("/").pop()!;

function report(diags: Diag[], extra = "") {
  if (json) console.log(JSON.stringify({ ok: diags.length === 0, diagnostics: diags }));
  else {
    for (const d of diags) console.log(format(name, d));
    if (extra) console.log(extra);
  }
}

let js: string;
try {
  js = compile(src, cmd === "check" ? "check" : "run");
} catch (e) {
  const errs = e instanceof AggregateError ? e.errors : [e];
  if (!errs.every((x) => x instanceof VowError)) throw e;
  report(errs.map(toDiag), `${errs.length} error${errs.length === 1 ? "" : "s"}; nothing was run`);
  Deno.exit(1);
}
if (cmd === "check") {
  const { diags, stats } = await runChecks(js!, name);
  report(diags, diags.length ? `${diags.length} error(s)` :
    `ok: types and effects check; ${stats.examples} example(s), ${stats.laws} law(s), ${stats.contracts} contract(s) checked on ${stats.inputs} generated inputs`);
  Deno.exit(diags.length ? 1 : 0);
} else if (cmd === "build") {
  const o = rest.indexOf("-o");
  const outPath = o >= 0 ? rest[o + 1] : file.replace(/\.vow$/, "") + ".js";
  await Deno.writeTextFile(outPath, js!);
} else {
  const dir = await Deno.makeTempDir({ prefix: "vow-run-" });
  await Deno.writeTextFile(`${dir}/prog.mjs`, js!);
  await import("file://" + `${dir}/prog.mjs`);
}

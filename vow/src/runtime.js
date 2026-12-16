// Vow runtime, prepended to every compiled program. Plain JS, no imports.
const R = (() => {
  class VowRuntimeError extends Error {
    constructor(code, msg, line) { super(msg); this.code = code; this.line = line; }
  }
  const err = (code, msg, line) => { throw new VowRuntimeError(code, msg, line); };
  let fuel = 0, fuelLimit = Infinity;
  const SUR = /[\uD800-\uDFFF]/;
  const cps = (s) => (SUR.test(s) ? Array.from(s) : null);
  const None = { $: "None", v: [] };
  const Some = (x) => ({ $: "Some", v: [x] });
  const eq = (a, b) => {
    if (a === b) return true;
    if (typeof a !== "object" || typeof b !== "object" || a === null || b === null) return false;
    if (Array.isArray(a)) {
      if (!Array.isArray(b) || a.length !== b.length) return false;
      for (let i = 0; i < a.length; i++) if (!eq(a[i], b[i])) return false;
      return true;
    }
    if (a instanceof Map) {
      if (!(b instanceof Map) || a.size !== b.size) return false;
      for (const [k, v] of a) if (!b.has(k) || !eq(v, b.get(k))) return false;
      return true;
    }
    const ka = Object.keys(a), kb = Object.keys(b);
    if (ka.length !== kb.length) return false;
    for (const k of ka) if (!eq(a[k], b[k])) return false;
    return true;
  };
  const cmpStr = (a, b) => {
    if (!SUR.test(a) && !SUR.test(b)) return a < b ? -1 : a > b ? 1 : 0;
    const x = Array.from(a), y = Array.from(b);
    for (let i = 0; i < Math.min(x.length, y.length); i++) {
      const d = x[i].codePointAt(0) - y[i].codePointAt(0);
      if (d) return d < 0 ? -1 : 1;
    }
    return x.length - y.length < 0 ? -1 : x.length > y.length ? 1 : 0;
  };
  const cmp = (a, b) => {
    if (typeof a === "string") return cmpStr(a, b);
    if (typeof a === "bigint") return a < b ? -1 : a > b ? 1 : 0;
    if (Array.isArray(a)) {
      for (let i = 0; i < Math.min(a.length, b.length); i++) { const c = cmp(a[i], b[i]); if (c) return c; }
      return a.length < b.length ? -1 : a.length > b.length ? 1 : 0;
    }
    return 0;
  };
  const show = (x) => {
    if (typeof x === "bigint") return x.toString();
    if (typeof x === "boolean") return x ? "true" : "false";
    if (typeof x === "string") return x;
    return repr(x);
  };
  const repr = (x) => {
    if (typeof x === "string") return JSON.stringify(x);
    if (typeof x === "bigint" || typeof x === "boolean") return show(x);
    if (typeof x === "function") return "<fn>";
    if (Array.isArray(x)) return "[" + x.map(repr).join(", ") + "]";
    if (x instanceof Map) return "Map{" + [...x].map(([k, v]) => repr(k) + ": " + repr(v)).join(", ") + "}";
    if (x && typeof x === "object" && "$" in x) return x.v.length ? `${x.$}(${x.v.map(repr).join(", ")})` : x.$;
    if (x && typeof x === "object") return "{" + Object.entries(x).map(([k, v]) => `${k}: ${repr(v)}`).join(", ") + "}";
    return String(x);
  };
  const toNum = (i, line) => {
    if (i < -9007199254740991n || i > 9007199254740991n) err("E603", `index ${i} out of range`, line);
    return Number(i);
  };
  const len = (x) => {
    if (typeof x === "string") { const c = cps(x); return BigInt(c ? c.length : x.length); }
    if (x instanceof Map) return BigInt(x.size);
    return BigInt(x.length);
  };
  const idx = (xs, i, line) => {
    const n = toNum(i, line);
    if (n < 0 || n >= xs.length) err("E603", `index ${i} out of range for list of length ${xs.length}`, line);
    return xs[n];
  };
  const sidx = (s, i, line) => {
    const c = cps(s) ?? s;
    const n = toNum(i, line);
    if (n < 0 || n >= c.length) err("E603", `index ${i} out of range for string of length ${c.length}`, line);
    return c[n];
  };
  const setIdx = (xs, i, v, line) => {
    const n = toNum(i, line);
    if (n < 0 || n >= xs.length) err("E603", `index ${i} out of range for list of length ${xs.length}`, line);
    xs[n] = v;
  };
  const mget = (m, k, line) => {
    if (!m.has(k)) err("E604", `key ${repr(k)} not in map (use get or get_or)`, line);
    return m.get(k);
  };
  const tdiv = (a, b, line) => { if (b === 0n) err("E601", "division by zero", line); return a / b; };
  const trem = (a, b, line) => { if (b === 0n) err("E601", "division by zero", line); return a % b; };
  const fdiv = (a, b, line) => {
    if (b === 0n) err("E601", "division by zero", line);
    const q = a / b;
    return (a % b !== 0n && ((a < 0n) !== (b < 0n))) ? q - 1n : q;
  };
  const fmod = (a, b, line) => { if (b === 0n) err("E601", "division by zero", line); return a - fdiv(a, b, line) * b; };
  const sliceAny = (x, a, b) => {
    if (typeof x === "string") {
      const c = cps(x);
      const n = c ? c.length : x.length;
      const lo = Math.max(0, Math.min(n, Number(a))), hi = Math.max(lo, Math.min(n, Number(b)));
      return c ? c.slice(lo, hi).join("") : x.slice(lo, hi);
    }
    const n = x.length;
    const lo = Math.max(0, Math.min(n, Number(a))), hi = Math.max(lo, Math.min(n, Number(b)));
    return x.slice(lo, hi);
  };
  let stdinText = null;
  const readStdin = () => {
    if (stdinText !== null) return stdinText;
    if (typeof Deno !== "undefined") {
      const chunks = [];
      const buf = new Uint8Array(65536);
      let total = 0;
      for (;;) {
        const n = Deno.stdin.readSync(buf);
        if (n === null || n === 0) break;
        chunks.push(buf.slice(0, n));
        total += n;
      }
      const all = new Uint8Array(total);
      let o = 0;
      for (const c of chunks) { all.set(c, o); o += c.length; }
      stdinText = new TextDecoder().decode(all);
    } else {
      // deno-lint-ignore no-undef
      stdinText = require("fs").readFileSync(0, "utf8");
    }
    return stdinText;
  };
  const out = [];
  let outLen = 0;
  const flush = () => {
    if (!out.length) return;
    const s = out.join("");
    out.length = 0;
    outLen = 0;
    if (typeof Deno !== "undefined") {
      const bytes = new TextEncoder().encode(s);
      let o = 0;
      while (o < bytes.length) o += Deno.stdout.writeSync(bytes.subarray(o));
    } else process.stdout.write(s);
  };
  const emit = (s) => { out.push(s); outLen += s.length; if (outLen > 1 << 20) flush(); };
  const B = {
    len, str: show,
    parse_int: (s) => (/^-?[0-9]+$/.test(s) ? Some(BigInt(s)) : None),
    chars: (s) => Array.from(s),
    split: (s, sep, line) => { if (sep === "") err("E605", "split separator is empty (use chars(s))", line); return s.split(sep); },
    words: (s) => s.split(/[ \t\n\r\f\v]+/).filter((w) => w !== ""),
    join: (xs, sep) => xs.join(sep),
    trim: (s) => s.replace(/^[ \t\n\r\f\v]+|[ \t\n\r\f\v]+$/g, ""),
    lower: (s) => s.replace(/[A-Z]/g, (c) => c.toLowerCase()),
    upper: (s) => s.replace(/[a-z]/g, (c) => c.toUpperCase()),
    starts_with: (s, p) => s.startsWith(p), ends_with: (s, p) => s.endsWith(p),
    find: (s, p) => { const i = s.indexOf(p); if (i < 0) return -1n; return BigInt(Array.from(s.slice(0, i)).length); },
    ord: (c, line) => { const a = Array.from(c); if (a.length !== 1) err("E605", `ord expects one character, got ${repr(c)}`, line); return BigInt(a[0].codePointAt(0)); },
    chr: (n, line) => { if (n < 0n || n > 0x10FFFFn) err("E605", `chr: ${n} is not a code point`, line); return String.fromCodePoint(Number(n)); },
    repeat: (s, n, line) => { if (n < 0n) err("E605", "repeat count is negative", line); return s.repeat(Number(n)); },
    is_letter: (c) => /^[A-Za-z]$/.test(c), is_digit: (c) => /^[0-9]$/.test(c), is_space: (c) => /^[ \t\n\r\f\v]$/.test(c),
    push: (xs, v) => { xs.push(v); },
    pop: (xs, line) => { if (!xs.length) err("E606", "pop from an empty list", line); return xs.pop(); },
    insert: (xs, i, v, line) => { const n = toNum(i, line); if (n < 0 || n > xs.length) err("E603", `insert index ${i} out of range`, line); xs.splice(n, 0, v); },
    remove_at: (xs, i, line) => { const n = toNum(i, line); if (n < 0 || n >= xs.length) err("E603", `remove_at index ${i} out of range`, line); return xs.splice(n, 1)[0]; },
    has: (m, k) => m.has(k), get: (m, k) => (m.has(k) ? Some(m.get(k)) : None), get_or: (m, k, d) => (m.has(k) ? m.get(k) : d),
    keys: (m) => [...m.keys()], values: (m) => [...m.values()], delete: (m, k) => { m.delete(k); },
    sort: (xs) => [...xs].sort(cmp),
    sort_by: (xs, f) => xs.map((x, i) => [f(x), i, x]).sort((a, b) => cmp(a[0], b[0]) || a[1] - b[1]).map((t) => t[2]),
    reverse: (xs) => [...xs].reverse(),
    contains: (xs, v) => xs.some((x) => eq(x, v)),
    index_of: (xs, v) => BigInt(xs.findIndex((x) => eq(x, v))),
    map: (xs, f) => xs.map((x) => f(x)), filter: (xs, f) => xs.filter((x) => f(x)),
    fold: (xs, init, f) => xs.reduce((acc, x) => f(acc, x), init),
    all: (xs, f) => xs.every((x) => f(x)), any: (xs, f) => xs.some((x) => f(x)),
    sum: (xs) => xs.reduce((a, b) => a + b, 0n),
    min: (a, b) => (cmp(a, b) <= 0 ? a : b), max: (a, b) => (cmp(a, b) >= 0 ? a : b),
    abs: (a) => (a < 0n ? -a : a), quot: tdiv, rem: trem, fdiv, fmod,
    pow: (a, n, line) => { if (n < 0n) err("E605", "pow exponent is negative", line); return a ** n; },
    range: (a, b) => { const r = []; for (let i = a; i < b; i++) r.push(i); return r; },
    unwrap_or: (o, d) => (o.$ === "Some" ? o.v[0] : d), is_some: (o) => o.$ === "Some",
    fail: (msg, line) => err("E600", msg, line),
    read_all: () => readStdin(),
    read_lines: () => { const t = readStdin(); if (t === "") return []; const ls = t.split("\n"); if (ls[ls.length - 1] === "") ls.pop(); return ls.map((l) => l.endsWith("\r") ? l.slice(0, -1) : l); },
    print: (x) => emit(show(x) + "\n"), write: (s) => emit(s),
    slice: sliceAny,
  };
  return {
    VowRuntimeError, err, eq, cmp, show, repr, len, idx, sidx, setIdx, mget, Some, None, B, flush,
    tick: (line) => { if (++fuel > fuelLimit) err("E610", "did not finish within the step limit (infinite loop?)", line); },
    setFuel: (n) => { fuel = 0; fuelLimit = n; },
    add: (a, b) => a + b, cat: (a, b) => [...a, ...b],
    lt: (a, b) => (typeof a === "string" ? cmpStr(a, b) < 0 : a < b),
    le: (a, b) => (typeof a === "string" ? cmpStr(a, b) <= 0 : a <= b),
    gt: (a, b) => (typeof a === "string" ? cmpStr(a, b) > 0 : a > b),
    ge: (a, b) => (typeof a === "string" ? cmpStr(a, b) >= 0 : a >= b),
    runMain: (main) => {
      try { main(); flush(); } catch (e) {
        flush();
        if (e instanceof VowRuntimeError) {
          const msg = `runtime error[${e.code}]${e.line ? " at line " + e.line : ""}: ${e.message}\n`;
          if (typeof Deno !== "undefined") { Deno.stderr.writeSync(new TextEncoder().encode(msg)); Deno.exit(1); }
          else { process.stderr.write(msg); process.exit(1); }
        }
        if (e instanceof RangeError) {
          const msg = `runtime error[E611]: ${e.message} (recursion too deep?)\n`;
          if (typeof Deno !== "undefined") { Deno.stderr.writeSync(new TextEncoder().encode(msg)); Deno.exit(1); }
          else { process.stderr.write(msg); process.exit(1); }
        }
        throw e;
      }
    },
  };
})();

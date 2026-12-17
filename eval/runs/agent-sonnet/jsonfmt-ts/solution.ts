type V = string | { num: string } | boolean | null | V[] | Map<string, V>;

class Err extends Error {}

function parse(s: string): V {
  let i = 0;
  const ws = () => {
    while (i < s.length && (s[i] === " " || s[i] === "\t" || s[i] === "\r" || s[i] === "\n")) i++;
  };
  const fail = (): never => {
    throw new Err("bad");
  };
  const str = (): string => {
    i++;
    let out = "";
    for (;;) {
      if (i >= s.length) fail();
      const c = s.charCodeAt(i);
      if (c === 0x22) {
        i++;
        return out;
      }
      if (c < 0x20) fail();
      if (c === 0x5c) {
        i++;
        const e = s[i];
        i++;
        switch (e) {
          case '"': out += '"'; break;
          case "\\": out += "\\"; break;
          case "/": out += "/"; break;
          case "b": out += "\b"; break;
          case "f": out += "\f"; break;
          case "n": out += "\n"; break;
          case "r": out += "\r"; break;
          case "t": out += "\t"; break;
          case "u": {
            const h = s.slice(i, i + 4);
            if (!/^[0-9a-fA-F]{4}$/.test(h)) fail();
            out += String.fromCharCode(parseInt(h, 16));
            i += 4;
            break;
          }
          default: fail();
        }
      } else {
        out += s[i];
        i++;
      }
    }
  };
  const val = (): V => {
    ws();
    if (i >= s.length) fail();
    const c = s[i];
    if (c === "{") {
      i++;
      const m = new Map<string, V>();
      ws();
      if (s[i] === "}") {
        i++;
        return m;
      }
      for (;;) {
        ws();
        if (s[i] !== '"') fail();
        const k = str();
        ws();
        if (s[i] !== ":") fail();
        i++;
        m.set(k, val());
        ws();
        if (s[i] === ",") {
          i++;
          continue;
        }
        if (s[i] === "}") {
          i++;
          return m;
        }
        fail();
      }
    }
    if (c === "[") {
      i++;
      const a: V[] = [];
      ws();
      if (s[i] === "]") {
        i++;
        return a;
      }
      for (;;) {
        a.push(val());
        ws();
        if (s[i] === ",") {
          i++;
          continue;
        }
        if (s[i] === "]") {
          i++;
          return a;
        }
        fail();
      }
    }
    if (c === '"') return str();
    for (const [lit, v] of [["true", true], ["false", false], ["null", null]] as [string, V][]) {
      if (s.startsWith(lit, i)) {
        i += lit.length;
        return v;
      }
    }
    const m = /^-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?/.exec(s.slice(i, i + 100000));
    if (!m) return fail();
    i += m[0].length;
    return { num: m[0] };
  };
  const v = val();
  ws();
  if (i < s.length) fail();
  return v;
}

function enc(s: string): string {
  let o = '"';
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    if (c === 0x22) o += '\\"';
    else if (c === 0x5c) o += "\\\\";
    else if (c === 10) o += "\\n";
    else if (c === 9) o += "\\t";
    else if (c === 13) o += "\\r";
    else if (c < 0x20) o += "\\u" + c.toString(16).padStart(4, "0");
    else if (c >= 0xd800 && c <= 0xdbff) {
      const d = s.charCodeAt(i + 1);
      if (d >= 0xdc00 && d <= 0xdfff) {
        o += s[i] + s[i + 1];
        i++;
      } else o += "\\u" + c.toString(16);
    } else if (c >= 0xdc00 && c <= 0xdfff) o += "\\u" + c.toString(16);
    else o += s[i];
  }
  return o + '"';
}

function fmt(v: V, ind: string): string {
  if (v === null) return "null";
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "string") return enc(v);
  if (Array.isArray(v)) {
    if (v.length === 0) return "[]";
    const n = ind + "  ";
    return "[\n" + v.map((x) => n + fmt(x, n)).join(",\n") + "\n" + ind + "]";
  }
  if (v instanceof Map) {
    if (v.size === 0) return "{}";
    const n = ind + "  ";
    const keys = [...v.keys()].sort();
    return "{\n" + keys.map((k) => n + enc(k) + ": " + fmt(v.get(k)!, n)).join(",\n") + "\n" + ind + "}";
  }
  return v.num;
}

const bytes = await new Response(Deno.stdin.readable).arrayBuffer();
let out: string;
try {
  const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
  out = fmt(parse(text), "") + "\n";
} catch (_e) {
  out = "ERR\n";
}
await Deno.stdout.write(new TextEncoder().encode(out));

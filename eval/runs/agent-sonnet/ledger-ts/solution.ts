const text = new TextDecoder().decode(await new Response(Deno.stdin.readable).arrayBuffer());
const acc = new Map<string, bigint>();
const out: string[] = [];

function parseAmt(s: string | undefined): bigint | null {
  if (s === undefined || !/^[+-]?\d+$/.test(s)) return null;
  const v = BigInt(s);
  return v > 0n ? v : null;
}

for (const line of text.split("\n")) {
  const t = line.trim().split(/\s+/).filter((x) => x.length > 0);
  if (t.length === 0) continue;
  const cmd = t[0];
  if (cmd === "OPEN") {
    if (acc.has(t[1])) out.push("ERR exists");
    else {
      acc.set(t[1], 0n);
      out.push("OK");
    }
  } else if (cmd === "DEPOSIT" || cmd === "WITHDRAW") {
    const bal = acc.get(t[1]);
    if (bal === undefined) {
      out.push("ERR unknown");
      continue;
    }
    const a = parseAmt(t[2]);
    if (a === null) {
      out.push("ERR amount");
      continue;
    }
    if (cmd === "DEPOSIT") acc.set(t[1], bal + a);
    else {
      if (a > bal) {
        out.push("ERR insufficient");
        continue;
      }
      acc.set(t[1], bal - a);
    }
    out.push("OK");
  } else if (cmd === "TRANSFER") {
    const f = acc.get(t[1]);
    const to = acc.get(t[2]);
    if (f === undefined || to === undefined) {
      out.push("ERR unknown");
      continue;
    }
    if (t[1] === t[2]) {
      out.push("ERR self");
      continue;
    }
    const a = parseAmt(t[3]);
    if (a === null) {
      out.push("ERR amount");
      continue;
    }
    if (a > f) {
      out.push("ERR insufficient");
      continue;
    }
    acc.set(t[1], f - a);
    acc.set(t[2], to + a);
    out.push("OK");
  } else if (cmd === "BALANCE") {
    const b = acc.get(t[1]);
    out.push(b === undefined ? "ERR unknown" : b.toString());
  }
}
let total = 0n;
for (const v of acc.values()) total += v;
out.push("TOTAL " + total.toString());
console.log(out.join("\n"));

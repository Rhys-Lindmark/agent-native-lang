const decoder = new TextDecoder();
const chunks: Uint8Array[] = [];
for await (const chunk of Deno.stdin.readable) {
  chunks.push(chunk);
}
let totalLen = 0;
for (const c of chunks) totalLen += c.length;
const buf = new Uint8Array(totalLen);
let off = 0;
for (const c of chunks) {
  buf.set(c, off);
  off += c.length;
}
const input = decoder.decode(buf);
const lines = input.split("\n");

const accounts = new Map<string, number>();

function isPositiveInt(s: string): boolean {
  if (!/^\d+$/.test(s)) return false;
  const n = Number(s);
  return Number.isSafeInteger(n) && n > 0;
}

const out: string[] = [];

for (const raw of lines) {
  const line = raw.trim();
  if (line === "") continue;
  const parts = line.split(/\s+/);
  const cmd = parts[0];

  if (cmd === "OPEN") {
    const name = parts[1];
    if (accounts.has(name)) {
      out.push("ERR exists");
    } else {
      accounts.set(name, 0);
      out.push("OK");
    }
  } else if (cmd === "DEPOSIT") {
    const name = parts[1];
    const amtStr = parts[2];
    if (!accounts.has(name)) {
      out.push("ERR unknown");
    } else if (!isPositiveInt(amtStr)) {
      out.push("ERR amount");
    } else {
      accounts.set(name, accounts.get(name)! + Number(amtStr));
      out.push("OK");
    }
  } else if (cmd === "WITHDRAW") {
    const name = parts[1];
    const amtStr = parts[2];
    if (!accounts.has(name)) {
      out.push("ERR unknown");
    } else if (!isPositiveInt(amtStr)) {
      out.push("ERR amount");
    } else {
      const amt = Number(amtStr);
      const bal = accounts.get(name)!;
      if (amt > bal) {
        out.push("ERR insufficient");
      } else {
        accounts.set(name, bal - amt);
        out.push("OK");
      }
    }
  } else if (cmd === "TRANSFER") {
    const from = parts[1];
    const to = parts[2];
    const amtStr = parts[3];
    if (!accounts.has(from) || !accounts.has(to)) {
      out.push("ERR unknown");
    } else if (from === to) {
      out.push("ERR self");
    } else if (!isPositiveInt(amtStr)) {
      out.push("ERR amount");
    } else {
      const amt = Number(amtStr);
      const fromBal = accounts.get(from)!;
      if (amt > fromBal) {
        out.push("ERR insufficient");
      } else {
        accounts.set(from, fromBal - amt);
        accounts.set(to, accounts.get(to)! + amt);
        out.push("OK");
      }
    }
  } else if (cmd === "BALANCE") {
    const name = parts[1];
    if (!accounts.has(name)) {
      out.push("ERR unknown");
    } else {
      out.push(String(accounts.get(name)!));
    }
  }
}

let total = 0;
for (const v of accounts.values()) total += v;
out.push(`TOTAL ${total}`);

console.log(out.join("\n"));

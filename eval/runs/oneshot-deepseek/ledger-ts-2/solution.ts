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

type Account = { balance: number };

const accounts = new Map<string, Account>();

function parseAmount(token: string): number | null {
  if (!/^-?\d+$/.test(token)) return null;
  const n = Number(token);
  if (!Number.isInteger(n)) return null;
  return n;
}

const lines = input.split("\n");
const output: string[] = [];

for (const rawLine of lines) {
  const line = rawLine.trim();
  if (line === "") continue;
  const parts = line.split(/\s+/);
  const cmd = parts[0];

  if (cmd === "OPEN") {
    const name = parts[1];
    if (accounts.has(name)) {
      output.push("ERR exists");
    } else {
      accounts.set(name, { balance: 0 });
      output.push("OK");
    }
  } else if (cmd === "DEPOSIT") {
    const name = parts[1];
    const amt = parseAmount(parts[2]);
    if (!accounts.has(name)) {
      output.push("ERR unknown");
    } else if (amt === null || amt <= 0) {
      output.push("ERR amount");
    } else {
      accounts.get(name)!.balance += amt;
      output.push("OK");
    }
  } else if (cmd === "WITHDRAW") {
    const name = parts[1];
    const amt = parseAmount(parts[2]);
    if (!accounts.has(name)) {
      output.push("ERR unknown");
    } else if (amt === null || amt <= 0) {
      output.push("ERR amount");
    } else if (accounts.get(name)!.balance < amt) {
      output.push("ERR insufficient");
    } else {
      accounts.get(name)!.balance -= amt;
      output.push("OK");
    }
  } else if (cmd === "TRANSFER") {
    const from = parts[1];
    const to = parts[2];
    const amt = parseAmount(parts[3]);
    if (!accounts.has(from) || !accounts.has(to)) {
      output.push("ERR unknown");
    } else if (from === to) {
      output.push("ERR self");
    } else if (amt === null || amt <= 0) {
      output.push("ERR amount");
    } else if (accounts.get(from)!.balance < amt) {
      output.push("ERR insufficient");
    } else {
      accounts.get(from)!.balance -= amt;
      accounts.get(to)!.balance += amt;
      output.push("OK");
    }
  } else if (cmd === "BALANCE") {
    const name = parts[1];
    if (!accounts.has(name)) {
      output.push("ERR unknown");
    } else {
      output.push(String(accounts.get(name)!.balance));
    }
  }
}

let total = 0;
for (const acc of accounts.values()) total += acc.balance;
output.push(`TOTAL ${total}`);

await Deno.stdout.write(new TextEncoder().encode(output.join("\n") + "\n"));

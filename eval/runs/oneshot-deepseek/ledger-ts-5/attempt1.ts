type Account = { balance: number };

const accounts = new Map<string, Account>();

function parseAmount(token: string | undefined): number | null {
  if (token === undefined) return null;
  if (!/^-?\d+$/.test(token)) return null;
  const n = Number(token);
  if (!Number.isInteger(n) || n <= 0) return null;
  return n;
}

function processLine(line: string): string {
  const parts = line.trim().split(/\s+/);
  const cmd = parts[0];

  switch (cmd) {
    case "OPEN": {
      const name = parts[1];
      if (accounts.has(name)) return "ERR exists";
      accounts.set(name, { balance: 0 });
      return "OK";
    }
    case "DEPOSIT": {
      const name = parts[1];
      const amt = parseAmount(parts[2]);
      if (!accounts.has(name)) return "ERR unknown";
      if (amt === null) return "ERR amount";
      accounts.get(name)!.balance += amt;
      return "OK";
    }
    case "WITHDRAW": {
      const name = parts[1];
      const amt = parseAmount(parts[2]);
      if (!accounts.has(name)) return "ERR unknown";
      if (amt === null) return "ERR amount";
      if (accounts.get(name)!.balance < amt) return "ERR insufficient";
      accounts.get(name)!.balance -= amt;
      return "OK";
    }
    case "TRANSFER": {
      const from = parts[1];
      const to = parts[2];
      const amt = parseAmount(parts[3]);
      const fromExists = accounts.has(from);
      const toExists = accounts.has(to);
      if (!fromExists || !toExists) return "ERR unknown";
      if (from === to) return "ERR self";
      if (amt === null) return "ERR amount";
      if (accounts.get(from)!.balance < amt) return "ERR insufficient";
      accounts.get(from)!.balance -= amt;
      accounts.get(to)!.balance += amt;
      return "OK";
    }
    case "BALANCE": {
      const name = parts[1];
      if (!accounts.has(name)) return "ERR unknown";
      return String(accounts.get(name)!.balance);
    }
    default:
      return "ERR unknown";
  }
}

const decoder = new TextDecoder();
const buf = new Uint8Array(65536);
let pending = "";
const outputs: string[] = [];

while (true) {
  const n = await Deno.stdin.read(buf);
  if (n === null) break;
  pending += decoder.decode(buf.subarray(0, n), { stream: true });
  let idx: number;
  while ((idx = pending.indexOf("\n")) >= 0) {
    const line = pending.slice(0, idx);
    pending = pending.slice(idx + 1);
    if (line.trim() !== "") {
      outputs.push(processLine(line));
    }
  }
}
pending += decoder.decode();
if (pending.trim() !== "") {
  outputs.push(processLine(pending));
}

let total = 0;
for (const acc of accounts.values()) total += acc.balance;
outputs.push(`TOTAL ${total}`);

const encoder = new TextEncoder();
await Deno.stdout.write(encoder.encode(outputs.join("\n") + "\n"));

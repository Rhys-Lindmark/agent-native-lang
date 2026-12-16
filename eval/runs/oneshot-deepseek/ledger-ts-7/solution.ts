type Account = { balance: number };

function parseAmount(token: string): number | null {
  if (!/^[+-]?\d+$/.test(token)) return null;
  const n = Number(token);
  if (!Number.isSafeInteger(n)) return null;
  return n;
}

const accounts = new Map<string, Account>();
const out: string[] = [];

const decoder = new TextDecoder();
const encoder = new TextEncoder();
const buf = new Uint8Array(4096);

async function readLine(): Promise<string | null> {
  let line = "";
  let gotAny = false;
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) {
      if (!gotAny) return null;
      return line;
    }
    gotAny = true;
    for (let i = 0; i < n; i++) {
      const c = buf[i]!;
      if (c === 10) {
        return line;
      }
      if (c !== 13) {
        line += String.fromCharCode(c);
      }
    }
  }
}

function handle(line: string): void {
  const tokens = line.trim().split(/\s+/);
  const cmd = tokens[0]!;

  switch (cmd) {
    case "OPEN": {
      const name = tokens[1]!;
      if (accounts.has(name)) {
        out.push("ERR exists");
        return;
      }
      accounts.set(name, { balance: 0 });
      out.push("OK");
      return;
    }
    case "DEPOSIT": {
      const name = tokens[1]!;
      const amtTok = tokens[2]!;
      const acct = accounts.get(name);
      if (!acct) {
        out.push("ERR unknown");
        return;
      }
      const amt = parseAmount(amtTok);
      if (amt === null || amt <= 0) {
        out.push("ERR amount");
        return;
      }
      acct.balance += amt;
      out.push("OK");
      return;
    }
    case "WITHDRAW": {
      const name = tokens[1]!;
      const amtTok = tokens[2]!;
      const acct = accounts.get(name);
      if (!acct) {
        out.push("ERR unknown");
        return;
      }
      const amt = parseAmount(amtTok);
      if (amt === null || amt <= 0) {
        out.push("ERR amount");
        return;
      }
      if (amt > acct.balance) {
        out.push("ERR insufficient");
        return;
      }
      acct.balance -= amt;
      out.push("OK");
      return;
    }
    case "TRANSFER": {
      const from = tokens[1]!;
      const to = tokens[2]!;
      const amtTok = tokens[3]!;
      const fromAcct = accounts.get(from);
      const toAcct = accounts.get(to);
      if (!fromAcct || !toAcct) {
        out.push("ERR unknown");
        return;
      }
      if (from === to) {
        out.push("ERR self");
        return;
      }
      const amt = parseAmount(amtTok);
      if (amt === null || amt <= 0) {
        out.push("ERR amount");
        return;
      }
      if (amt > fromAcct.balance) {
        out.push("ERR insufficient");
        return;
      }
      fromAcct.balance -= amt;
      toAcct.balance += amt;
      out.push("OK");
      return;
    }
    case "BALANCE": {
      const name = tokens[1]!;
      const acct = accounts.get(name);
      if (!acct) {
        out.push("ERR unknown");
        return;
      }
      out.push(String(acct.balance));
      return;
    }
    default: {
      out.push("ERR unknown");
      return;
    }
  }
}

while (true) {
  const line = await readLine();
  if (line === null) break;
  if (line.trim() === "") continue;
  handle(line);
}

let total = 0;
for (const acct of accounts.values()) {
  total += acct.balance;
}
out.push(`TOTAL ${total}`);

await Deno.stdout.write(encoder.encode(out.join("\n") + "\n"));
void decoder;

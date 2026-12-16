type Account = { balance: number };

function parseAmount(token: string | undefined): number | null {
  if (token === undefined) return null;
  if (!/^-?\d+$/.test(token)) return null;
  const n = Number(token);
  if (!Number.isSafeInteger(n)) return null;
  if (n <= 0) return null;
  return n;
}

function main(): void {
  const accounts = new Map<string, Account>();
  const out: string[] = [];

  const decoder = new TextDecoder();
  const buf = new Uint8Array(65536);
  let pending = "";

  const processLine = (line: string): void => {
    const trimmed = line.trim();
    if (trimmed === "") return;
    const parts = trimmed.split(/\s+/);
    const cmd = parts[0]!;
    const args = parts.slice(1);

    if (cmd === "OPEN") {
      const name = args[0];
      if (name === undefined) {
        out.push("ERR unknown");
        return;
      }
      if (accounts.has(name)) {
        out.push("ERR exists");
        return;
      }
      accounts.set(name, { balance: 0 });
      out.push("OK");
      return;
    }

    if (cmd === "DEPOSIT" || cmd === "WITHDRAW") {
      const name = args[0];
      const amtTok = args[1];
      if (name === undefined || !accounts.has(name)) {
        out.push("ERR unknown");
        return;
      }
      const amt = parseAmount(amtTok);
      if (amt === null) {
        out.push("ERR amount");
        return;
      }
      const acct = accounts.get(name)!;
      if (cmd === "DEPOSIT") {
        acct.balance += amt;
        out.push("OK");
      } else {
        if (acct.balance < amt) {
          out.push("ERR insufficient");
          return;
        }
        acct.balance -= amt;
        out.push("OK");
      }
      return;
    }

    if (cmd === "TRANSFER") {
      const from = args[0];
      const to = args[1];
      const amtTok = args[2];
      if (
        from === undefined ||
        to === undefined ||
        !accounts.has(from) ||
        !accounts.has(to)
      ) {
        out.push("ERR unknown");
        return;
      }
      if (from === to) {
        out.push("ERR self");
        return;
      }
      const amt = parseAmount(amtTok);
      if (amt === null) {
        out.push("ERR amount");
        return;
      }
      const src = accounts.get(from)!;
      if (src.balance < amt) {
        out.push("ERR insufficient");
        return;
      }
      src.balance -= amt;
      accounts.get(to)!.balance += amt;
      out.push("OK");
      return;
    }

    if (cmd === "BALANCE") {
      const name = args[0];
      if (name === undefined || !accounts.has(name)) {
        out.push("ERR unknown");
        return;
      }
      out.push(String(accounts.get(name)!.balance));
      return;
    }

    out.push("ERR unknown");
  };

  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    pending += decoder.decode(buf.subarray(0, n), { stream: true });
    let idx: number;
    while ((idx = pending.indexOf("\n")) >= 0) {
      const line = pending.slice(0, idx);
      pending = pending.slice(idx + 1);
      processLine(line);
    }
  }
  pending += decoder.decode();
  if (pending.length > 0) {
    processLine(pending);
  }

  let total = 0;
  for (const acct of accounts.values()) total += acct.balance;
  out.push(`TOTAL ${total}`);

  Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
}

main();

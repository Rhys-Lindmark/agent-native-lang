async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(1 << 16);
  let leftover = "";
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();
  leftover = "";
  void leftover;

  const accounts = new Map<string, number>();
  const out: string[] = [];

  const isPositiveInt = (s: string): boolean => /^[0-9]+$/.test(s) && Number(s) > 0;

  for (const rawLine of input.split("\n")) {
    const line = rawLine.trim();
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
    } else if (cmd === "DEPOSIT" || cmd === "WITHDRAW") {
      const name = parts[1];
      const amtStr = parts[2];
      if (!accounts.has(name)) {
        out.push("ERR unknown");
        continue;
      }
      if (!isPositiveInt(amtStr)) {
        out.push("ERR amount");
        continue;
      }
      const amt = Number(amtStr);
      const bal = accounts.get(name)!;
      if (cmd === "WITHDRAW") {
        if (amt > bal) {
          out.push("ERR insufficient");
        } else {
          accounts.set(name, bal - amt);
          out.push("OK");
        }
      } else {
        accounts.set(name, bal + amt);
        out.push("OK");
      }
    } else if (cmd === "TRANSFER") {
      const from = parts[1];
      const to = parts[2];
      const amtStr = parts[3];
      if (!accounts.has(from) || !accounts.has(to)) {
        out.push("ERR unknown");
        continue;
      }
      if (from === to) {
        out.push("ERR self");
        continue;
      }
      if (!isPositiveInt(amtStr)) {
        out.push("ERR amount");
        continue;
      }
      const amt = Number(amtStr);
      const fromBal = accounts.get(from)!;
      if (amt > fromBal) {
        out.push("ERR insufficient");
        continue;
      }
      accounts.set(from, fromBal - amt);
      accounts.set(to, accounts.get(to)! + amt);
      out.push("OK");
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

  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

await main();

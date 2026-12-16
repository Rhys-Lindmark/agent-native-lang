async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const buf = new Uint8Array(4096);
  let input = "";
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    input += decoder.decode(buf.subarray(0, n), { stream: true });
  }
  input += decoder.decode();

  const accounts = new Map<string, number>();
  const out: string[] = [];

  const isPositiveInt = (s: string): boolean => {
    if (s.length === 0) return false;
    for (const c of s) {
      if (c < "0" || c > "9") return false;
    }
    const v = Number(s);
    return Number.isSafeInteger(v) && v > 0;
  };

  for (const rawLine of input.split("\n")) {
    const line = rawLine.trim();
    if (line.length === 0) continue;
    const parts = line.split(/\s+/);
    const cmd = parts[0];

    switch (cmd) {
      case "OPEN": {
        const name = parts[1];
        if (name === undefined) { out.push("ERR unknown"); break; }
        if (accounts.has(name)) { out.push("ERR exists"); break; }
        accounts.set(name, 0);
        out.push("OK");
        break;
      }
      case "DEPOSIT": {
        const name = parts[1];
        const amtStr = parts[2];
        if (name === undefined || !accounts.has(name)) { out.push("ERR unknown"); break; }
        if (amtStr === undefined || !isPositiveInt(amtStr)) { out.push("ERR amount"); break; }
        const amt = Number(amtStr);
        accounts.set(name, accounts.get(name)! + amt);
        out.push("OK");
        break;
      }
      case "WITHDRAW": {
        const name = parts[1];
        const amtStr = parts[2];
        if (name === undefined || !accounts.has(name)) { out.push("ERR unknown"); break; }
        if (amtStr === undefined || !isPositiveInt(amtStr)) { out.push("ERR amount"); break; }
        const amt = Number(amtStr);
        const bal = accounts.get(name)!;
        if (amt > bal) { out.push("ERR insufficient"); break; }
        accounts.set(name, bal - amt);
        out.push("OK");
        break;
      }
      case "TRANSFER": {
        const from = parts[1];
        const to = parts[2];
        const amtStr = parts[3];
        if (from === undefined || to === undefined || !accounts.has(from) || !accounts.has(to)) {
          out.push("ERR unknown");
          break;
        }
        if (from === to) { out.push("ERR self"); break; }
        if (amtStr === undefined || !isPositiveInt(amtStr)) { out.push("ERR amount"); break; }
        const amt = Number(amtStr);
        const fromBal = accounts.get(from)!;
        if (amt > fromBal) { out.push("ERR insufficient"); break; }
        accounts.set(from, fromBal - amt);
        accounts.set(to, accounts.get(to)! + amt);
        out.push("OK");
        break;
      }
      case "BALANCE": {
        const name = parts[1];
        if (name === undefined || !accounts.has(name)) { out.push("ERR unknown"); break; }
        out.push(String(accounts.get(name)!));
        break;
      }
      default:
        out.push("ERR unknown");
        break;
    }
  }

  let total = 0;
  for (const v of accounts.values()) total += v;
  out.push(`TOTAL ${total}`);

  const enc = new TextEncoder();
  await Deno.stdout.write(enc.encode(out.join("\n") + "\n"));
}

await main();

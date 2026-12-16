async function main(): Promise<void> {
  const decoder = new TextDecoder();
  const input = decoder.decode(await Deno.stdin.readable
    ? await new Response(Deno.stdin.readable).arrayBuffer()
    : new ArrayBuffer(0));
  const lines = input.split("\n");

  const accounts = new Map<string, number>();

  const out: string[] = [];

  const isPositiveInt = (s: string): boolean => {
    if (!/^\d+$/.test(s)) return false;
    const n = Number(s);
    return Number.isSafeInteger(n) && n > 0;
  };

  for (const raw of lines) {
    const line = raw.trim();
    if (line === "") continue;
    const parts = line.split(/\s+/);
    const cmd = parts[0];

    switch (cmd) {
      case "OPEN": {
        const name = parts[1];
        if (accounts.has(name)) {
          out.push("ERR exists");
        } else {
          accounts.set(name, 0);
          out.push("OK");
        }
        break;
      }
      case "DEPOSIT": {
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
        break;
      }
      case "WITHDRAW": {
        const name = parts[1];
        const amtStr = parts[2];
        if (!accounts.has(name)) {
          out.push("ERR unknown");
        } else if (!isPositiveInt(amtStr)) {
          out.push("ERR amount");
        } else if (accounts.get(name)! < Number(amtStr)) {
          out.push("ERR insufficient");
        } else {
          accounts.set(name, accounts.get(name)! - Number(amtStr));
          out.push("OK");
        }
        break;
      }
      case "TRANSFER": {
        const from = parts[1];
        const to = parts[2];
        const amtStr = parts[3];
        if (!accounts.has(from) || !accounts.has(to)) {
          out.push("ERR unknown");
        } else if (from === to) {
          out.push("ERR self");
        } else if (!isPositiveInt(amtStr)) {
          out.push("ERR amount");
        } else if (accounts.get(from)! < Number(amtStr)) {
          out.push("ERR insufficient");
        } else {
          accounts.set(from, accounts.get(from)! - Number(amtStr));
          accounts.set(to, accounts.get(to)! + Number(amtStr));
          out.push("OK");
        }
        break;
      }
      case "BALANCE": {
        const name = parts[1];
        if (!accounts.has(name)) {
          out.push("ERR unknown");
        } else {
          out.push(String(accounts.get(name)!));
        }
        break;
      }
      default:
        // Unknown command; treat as no-op (not expected per spec)
        break;
    }
  }

  let total = 0;
  for (const v of accounts.values()) total += v;
  out.push(`TOTAL ${total}`);

  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

await main();

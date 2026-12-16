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

  const balances = new Map<string, number>();
  const out: string[] = [];

  const lines = input.split("\n");
  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (line === "") continue;
    const parts = line.split(/\s+/);
    const cmd = parts[0];

    if (cmd === "OPEN") {
      const name = parts[1];
      if (balances.has(name)) {
        out.push("ERR exists");
      } else {
        balances.set(name, 0);
        out.push("OK");
      }
    } else if (cmd === "DEPOSIT") {
      const name = parts[1];
      const amtStr = parts[2];
      if (!balances.has(name)) {
        out.push("ERR unknown");
        continue;
      }
      const amt = parseAmount(amtStr);
      if (amt === null) {
        out.push("ERR amount");
        continue;
      }
      balances.set(name, balances.get(name)! + amt);
      out.push("OK");
    } else if (cmd === "WITHDRAW") {
      const name = parts[1];
      const amtStr = parts[2];
      if (!balances.has(name)) {
        out.push("ERR unknown");
        continue;
      }
      const amt = parseAmount(amtStr);
      if (amt === null) {
        out.push("ERR amount");
        continue;
      }
      const bal = balances.get(name)!;
      if (amt > bal) {
        out.push("ERR insufficient");
        continue;
      }
      balances.set(name, bal - amt);
      out.push("OK");
    } else if (cmd === "TRANSFER") {
      const from = parts[1];
      const to = parts[2];
      const amtStr = parts[3];
      if (!balances.has(from) || !balances.has(to)) {
        out.push("ERR unknown");
        continue;
      }
      if (from === to) {
        out.push("ERR self");
        continue;
      }
      const amt = parseAmount(amtStr);
      if (amt === null) {
        out.push("ERR amount");
        continue;
      }
      const fromBal = balances.get(from)!;
      if (amt > fromBal) {
        out.push("ERR insufficient");
        continue;
      }
      balances.set(from, fromBal - amt);
      balances.set(to, balances.get(to)! + amt);
      out.push("OK");
    } else if (cmd === "BALANCE") {
      const name = parts[1];
      if (!balances.has(name)) {
        out.push("ERR unknown");
      } else {
        out.push(String(balances.get(name)!));
      }
    }
  }

  let total = 0;
  for (const v of balances.values()) total += v;
  out.push(`TOTAL ${total}`);

  await Deno.stdout.write(new TextEncoder().encode(out.join("\n") + "\n"));
}

function parseAmount(s: string): number | null {
  if (!/^-?\d+$/.test(s)) return null;
  const n = Number(s);
  if (!Number.isSafeInteger(n) || n <= 0) return null;
  return n;
}

await main();

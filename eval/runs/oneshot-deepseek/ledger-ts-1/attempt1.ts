const decoder = new TextDecoder();
const input = decoder.decode(await Deno.readAll(Deno.stdin));
const lines = input.split("\n");
const accounts = new Map<string, number>();
const out: string[] = [];

for (const rawLine of lines) {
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
  } else if (cmd === "DEPOSIT") {
    const name = parts[1];
    const amtStr = parts[2];
    const amt = Number(amtStr);
    if (!accounts.has(name)) {
      out.push("ERR unknown");
    } else if (!Number.isInteger(amt) || amt <= 0 || !/^-?\d+$/.test(amtStr)) {
      out.push("ERR amount");
    } else {
      accounts.set(name, accounts.get(name)! + amt);
      out.push("OK");
    }
  } else if (cmd === "WITHDRAW") {
    const name = parts[1];
    const amtStr = parts[2];
    const amt = Number(amtStr);
    if (!accounts.has(name)) {
      out.push("ERR unknown");
    } else if (!Number.isInteger(amt) || amt <= 0 || !/^-?\d+$/.test(amtStr)) {
      out.push("ERR amount");
    } else if (amt > accounts.get(name)!) {
      out.push("ERR insufficient");
    } else {
      accounts.set(name, accounts.get(name)! - amt);
      out.push("OK");
    }
  } else if (cmd === "TRANSFER") {
    const from = parts[1];
    const to = parts[2];
    const amtStr = parts[3];
    const amt = Number(amtStr);
    if (!accounts.has(from) || !accounts.has(to)) {
      out.push("ERR unknown");
    } else if (from === to) {
      out.push("ERR self");
    } else if (!Number.isInteger(amt) || amt <= 0 || !/^-?\d+$/.test(amtStr)) {
      out.push("ERR amount");
    } else if (amt > accounts.get(from)!) {
      out.push("ERR insufficient");
    } else {
      accounts.set(from, accounts.get(from)! - amt);
      accounts.set(to, accounts.get(to)! + amt);
      out.push("OK");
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

import * as readline from "node:readline";

const balances = new Map<string, number>();

function processLine(line: string): string {
  const parts = line.trim().split(/\s+/);
  if (parts.length === 0 || parts[0] === "") return "";
  const cmd = parts[0];

  if (cmd === "OPEN") {
    const name = parts[1];
    if (balances.has(name)) return "ERR exists";
    balances.set(name, 0);
    return "OK";
  }

  if (cmd === "DEPOSIT") {
    const name = parts[1];
    const amtStr = parts[2];
    if (!balances.has(name)) return "ERR unknown";
    const amt = Number(amtStr);
    if (!Number.isInteger(amt) || amt <= 0) return "ERR amount";
    balances.set(name, balances.get(name)! + amt);
    return "OK";
  }

  if (cmd === "WITHDRAW") {
    const name = parts[1];
    const amtStr = parts[2];
    if (!balances.has(name)) return "ERR unknown";
    const amt = Number(amtStr);
    if (!Number.isInteger(amt) || amt <= 0) return "ERR amount";
    if (amt > balances.get(name)!) return "ERR insufficient";
    balances.set(name, balances.get(name)! - amt);
    return "OK";
  }

  if (cmd === "TRANSFER") {
    const from = parts[1];
    const to = parts[2];
    const amtStr = parts[3];
    if (!balances.has(from) || !balances.has(to)) return "ERR unknown";
    if (from === to) return "ERR self";
    const amt = Number(amtStr);
    if (!Number.isInteger(amt) || amt <= 0) return "ERR amount";
    if (amt > balances.get(from)!) return "ERR insufficient";
    balances.set(from, balances.get(from)! - amt);
    balances.set(to, balances.get(to)! + amt);
    return "OK";
  }

  if (cmd === "BALANCE") {
    const name = parts[1];
    if (!balances.has(name)) return "ERR unknown";
    return String(balances.get(name)!);
  }

  return "ERR unknown";
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });

rl.on("line", (line: string) => {
  if (line.trim() === "") return;
  const result = processLine(line);
  if (result !== "") process.stdout.write(result + "\n");
});

rl.on("close", () => {
  let total = 0;
  for (const v of balances.values()) total += v;
  process.stdout.write("TOTAL " + total + "\n");
});

import * as readline from 'node:readline';

/**
 * Bank Ledger Simulation
 * Compiled with: tsc --strict --target es2022 --module nodenext
 * Runtime: Node 22
 */

const accounts: Map<string, number> = new Map();

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false,
});

// We use a promise-based wrapper for the readline interface to process lines sequentially
async function processLedger(): Promise<void> {
  for await (const line of rl) {
    const trimmed = line.trim();
    if (!trimmed) continue;

    const parts = trimmed.split(/\s+/);
    const command = parts[0];

    if (command === 'OPEN') {
      const name = parts[1];
      if (!name) continue;
      if (accounts.has(name)) {
        process.stdout.write('ERR exists\n');
      } else {
        accounts.set(name, 0);
        process.stdout.write('OK\n');
      }
    } else if (command === 'DEPOSIT') {
      const name = parts[1];
      const amtStr = parts[2];
      const amt = parseInt(amtStr, 10);

      if (!name || isNaN(amt)) continue;
      if (!accounts.has(name)) {
        process.stdout.write('ERR unknown\n');
      } else if (amt <= 0 || amtStr !== amt.toString()) {
        // Check for positive integer and ensure no decimals/garbage in string
        process.stdout.write('ERR amount\n');
      } else {
        accounts.set(name, (accounts.get(name) || 0) + amt);
        process.stdout.write('OK\n');
      }
    } else if (command === 'WITHDRAW') {
      const name = parts[1];
      const amtStr = parts[2];
      const amt = parseInt(amtStr, 10);

      if (!name || isNaN(amt)) continue;
      if (!accounts.has(name)) {
        process.stdout.write('ERR unknown\n');
      } else if (amt <= 0 || amtStr !== amt.toString()) {
        process.stdout.write('ERR amount\n');
      } else {
        const balance = accounts.get(name)!;
        if (balance < amt) {
          process.stdout.write('ERR insufficient\n');
        } else {
          accounts.set(name, balance - amt);
          process.stdout.write('OK\n');
        }
      }
    } else if (command === 'TRANSFER') {
      const from = parts[1];
      const to = parts[2];
      const amtStr = parts[3];
      const amt = parseInt(amtStr, 10);

      if (!from || !to || isNaN(amt)) continue;
      if (!accounts.has(from) || !accounts.has(to)) {
        process.stdout.write('ERR unknown\n');
      } else if (from === to) {
        process.stdout.write('ERR self\n');
      } else if (amt <= 0 || amtStr !== amt.toString()) {
        process.stdout.write('ERR amount\n');
      } else {
        const fromBalance = accounts.get(from)!;
        if (fromBalance < amt) {
          process.stdout.write('ERR insufficient\n');
        } else {
          accounts.set(from, fromBalance - amt);
          accounts.set(to, (accounts.get(to) || 0) + amt);
          process.stdout.write('OK\n');
        }
      }
    } else if (command === 'BALANCE') {
      const name = parts[1];
      if (!name) continue;
      if (!accounts.has(name)) {
        process.stdout.write('ERR unknown\n');
      } else {
        process.stdout.write(`${accounts.get(name)}\n`);
      }
    }
  }

  let total = 0;
  for (const balance of accounts.values()) {
    total += balance;
  }
  process.stdout.write(`TOTAL ${total}\n`);
}

processLedger().catch((err) => {
  // Silently exit as per requirements
});

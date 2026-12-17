// main.ts
import { stdin, stdout } from 'node:process';
import { createInterface } from 'node:readline/promises';

type AccountName = string;
type Amount = number;

interface Account {
  balance: Amount;
}

function main(): void {
  const accounts = new Map<AccountName, Account>();
  let total = 0;

  const rl = createInterface({
    input: stdin,
    output: stdout,
    terminal: false
  });

  async function processLine(line: string): Promise<void> {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length === 0) return; // ignore blank lines

    const [cmd, ...rest] = tokens;
    if (cmd === undefined) return;

    try {
      switch (cmd) {
        case 'OPEN': {
          const [name] = rest;
          if (name === undefined || name === '') {
            console.log('ERR unknown');
            return;
          }
          if (accounts.has(name)) {
            console.log('ERR exists');
            return;
          }
          accounts.set(name, { balance: 0 });
          total += 0;
          console.log('OK');
          break;
        }

        case 'DEPOSIT': {
          const [name, amtStr] = rest;
          if (name === undefined || amtStr === undefined) {
            console.log('ERR unknown');
            return;
          }
          if (!accounts.has(name)) {
            console.log('ERR unknown');
            return;
          }
          const amt = parseInt(amtStr, 10);
          if (isNaN(amt) || amt <= 0) {
            console.log('ERR amount');
            return;
          }
          const acc = accounts.get(name)!;
          acc.balance += amt;
          total += amt;
          console.log('OK');
          break;
        }

        case 'WITHDRAW': {
          const [name, amtStr] = rest;
          if (name === undefined || amtStr === undefined) {
            console.log('ERR unknown');
            return;
          }
          if (!accounts.has(name)) {
            console.log('ERR unknown');
            return;
          }
          const amt = parseInt(amtStr, 10);
          if (isNaN(amt) || amt <= 0) {
            console.log('ERR amount');
            return;
          }
          const acc = accounts.get(name)!;
          if (acc.balance < amt) {
            console.log('ERR insufficient');
            return;
          }
          acc.balance -= amt;
          total -= amt;
          console.log('OK');
          break;
        }

        case 'TRANSFER': {
          const [from, to, amtStr] = rest;
          if (from === undefined || to === undefined || amtStr === undefined) {
            console.log('ERR unknown');
            return;
          }
          if (!accounts.has(from) || !accounts.has(to)) {
            console.log('ERR unknown');
            return;
          }
          if (from === to) {
            console.log('ERR self');
            return;
          }
          const amt = parseInt(amtStr, 10);
          if (isNaN(amt) || amt <= 0) {
            console.log('ERR amount');
            return;
          }
          const fromAcc = accounts.get(from)!;
          const toAcc = accounts.get(to)!;
          if (fromAcc.balance < amt) {
            console.log('ERR insufficient');
            return;
          }
          fromAcc.balance -= amt;
          toAcc.balance += amt;
          total = total; // no change to total
          console.log('OK');
          break;
        }

        case 'BALANCE': {
          const [name] = rest;
          if (name === undefined || name === '') {
            console.log('ERR unknown');
            return;
          }
          if (!accounts.has(name)) {
            console.log('ERR unknown');
            return;
          }
          console.log(accounts.get(name)!.balance.toString());
          break;
        }

        default:
          console.log('ERR unknown');
      }
    } catch {
      // ensure we always print something for every command
      console.log('ERR unknown');
    }
  }

  async function run(): Promise<void> {
    for await (const line of rl) {
      await processLine(line);
    }
    console.log(`TOTAL ${total}`);
    rl.close();
  }

  run().catch(() => {
    console.log(`TOTAL ${total}`);
    rl.close();
  });
}

main();

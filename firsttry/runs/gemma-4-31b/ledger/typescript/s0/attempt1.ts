import * as readline from 'node:readline';

/**
 * Bank Ledger Simulation
 * Compiled with: tsc --strict --target es2022 --module nodenext
 * Run with: node <output.js>
 */

interface Ledger {
  accounts: Map<string, number>;
}

function main(): void {
  const ledger: Ledger = {
    accounts: new Map<string, number>(),
  };

  const rl = readline.createInterface({
    input: process.stdin,
    terminal: false,
  });

  rl.on('line', (line: string) => {
    const trimmed = line.trim();
    if (!trimmed) return;

    const parts = trimmed.split(/\s+/);
    const command = parts[0];

    switch (command) {
      case 'OPEN': {
        const name = parts[1];
        if (ledger.accounts.has(name)) {
          process.stdout.write('ERR exists\n');
        } else {
          ledger.accounts.set(name, 0);
          process.stdout.write('OK\n');
        }
        break;
      }

      case 'DEPOSIT': {
        const name = parts[1];
        const amtStr = parts[2];
        const amt = parseInt(amtStr, 10);

        if (!ledger.accounts.has(name)) {
          process.stdout.write('ERR unknown\n');
        } else if (isNaN(amt) || amt <= 0) {
          process.stdout.write('ERR amount\n');
        } else {
          const current = ledger.accounts.get(name)!;
          ledger.accounts.set(name, current + amt);
          process.stdout.write('OK\n');
        }
        break;
      }

      case 'WITHDRAW': {
        const name = parts[1];
        const amtStr = parts[2];
        const amt = parseInt(amtStr, 10);

        if (!ledger.accounts.has(name)) {
          process.stdout.write('ERR unknown\n');
        } else if (isNaN(amt) || amt <= 0) {
          process.stdout.write('ERR amount\n');
        } else {
          const current = ledger.accounts.get(name)!;
          if (current < amt) {
            process.stdout.write('ERR insufficient\n');
          } else {
            ledger.accounts.set(name, current - amt);
            process.stdout.write('OK\n');
          }
        }
        break;
      }

      case 'TRANSFER': {
        const from = parts[1];
        const to = parts[2];
        const amtStr = parts[3];
        const amt = parseInt(amtStr, 10);

        if (!ledger.accounts.has(from) || !ledger.accounts.has(to)) {
          process.stdout.write('ERR unknown\n');
        } else if (from === to) {
          process.stdout.write('ERR self\n');
        } else if (isNaN(amt) || amt <= 0) {
          process.stdout.write('ERR amount\n');
        } else {
          const fromBal = ledger.accounts.get(from)!;
          if (fromBal < amt) {
            process.stdout.write('ERR insufficient\n');
          } else {
            const toBal = ledger.accounts.get(to)!;
            ledger.accounts.set(from, fromBal - amt);
            ledger.accounts.set(to, toBal + amt);
            process.stdout.write('OK\n');
          }
        }
        break;
      }

      case 'BALANCE': {
        const name = parts[1];
        if (!ledger.accounts.has(name)) {
          process.stdout.write('ERR unknown\n');
        } else {
          process.stdout.write(`${ledger.accounts.get(name)}\n`);
        }
        break;
      }
    }
  });

  rl.on('close', () => {
    let total = 0;
    for (const balance of ledger.accounts.values()) {
      total += balance;
    }
    process.stdout.write(`TOTAL ${total}\n`);
  });
}

main();

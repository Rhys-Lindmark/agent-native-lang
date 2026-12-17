const fs = require('fs');

/**
 * Bank Ledger Simulator
 * Node.js 22 CommonJS script
 */

function solve() {
    // Read entire stdin synchronously
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const accounts = new Map();

    for (let line of lines) {
        line = line.trim();
        if (!line) continue;

        const parts = line.split(/\s+/);
        const cmd = parts[0];

        if (cmd === 'OPEN') {
            const name = parts[1];
            if (accounts.has(name)) {
                process.stdout.write('ERR exists\n');
            } else {
                accounts.set(name, 0);
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'DEPOSIT') {
            const name = parts[1];
            const amtStr = parts[2];
            const amt = parseInt(amtStr, 10);

            if (!accounts.has(name)) {
                process.stdout.write('ERR unknown\n');
            } else if (isNaN(amt) || amt <= 0 || amtStr !== String(amt)) {
                // Validates that AMT is a positive integer and exactly matches the token
                process.stdout.write('ERR amount\n');
            } else {
                accounts.set(name, accounts.get(name) + amt);
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'WITHDRAW') {
            const name = parts[1];
            const amtStr = parts[2];
            const amt = parseInt(amtStr, 10);

            if (!accounts.has(name)) {
                process.stdout.write('ERR unknown\n');
            } else if (isNaN(amt) || amt <= 0 || amtStr !== String(amt)) {
                process.stdout.write('ERR amount\n');
            } else if (accounts.get(name) < amt) {
                process.stdout.write('ERR insufficient\n');
            } else {
                accounts.set(name, accounts.get(name) - amt);
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'TRANSFER') {
            const from = parts[1];
            const to = parts[2];
            const amtStr = parts[3];
            const amt = parseInt(amtStr, 10);

            if (!accounts.has(from) || !accounts.has(to)) {
                process.stdout.write('ERR unknown\n');
            } else if (from === to) {
                process.stdout.write('ERR self\n');
            } else if (isNaN(amt) || amt <= 0 || amtStr !== String(amt)) {
                process.stdout.write('ERR amount\n');
            } else if (accounts.get(from) < amt) {
                process.stdout.write('ERR insufficient\n');
            } else {
                accounts.set(from, accounts.get(from) - amt);
                accounts.set(to, accounts.get(to) + amt);
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'BALANCE') {
            const name = parts[1];
            if (!accounts.has(name)) {
                process.stdout.write('ERR unknown\n');
            } else {
                process.stdout.write(accounts.get(name).toString() + '\n');
            }
        }
    }

    // Calculate final total
    let total = 0;
    for (let balance of accounts.values()) {
        total += balance;
    }
    process.stdout.write(`TOTAL ${total}\n`);
}

solve();

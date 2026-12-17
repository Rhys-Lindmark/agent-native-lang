const fs = require('fs');

const input = fs.readFileSync(0, 'utf8');
const lines = input.split('\n');

const accounts = new Map();
const output = [];

function isPositiveInteger(token) {
  if (token === undefined || token === null) return false;
  if (!/^\d+$/.test(token)) return false;
  const n = Number(token);
  return Number.isSafeInteger(n) && n > 0;
}

for (let raw of lines) {
  const line = raw.trim();
  if (line === '') continue;
  const parts = line.split(/\s+/);
  const cmd = parts[0];

  if (cmd === 'OPEN') {
    const name = parts[1];
    if (accounts.has(name)) {
      output.push('ERR exists');
    } else {
      accounts.set(name, 0);
      output.push('OK');
    }
  } else if (cmd === 'DEPOSIT') {
    const name = parts[1];
    const amtTok = parts[2];
    if (!accounts.has(name)) {
      output.push('ERR unknown');
    } else if (!isPositiveInteger(amtTok)) {
      output.push('ERR amount');
    } else {
      accounts.set(name, accounts.get(name) + Number(amtTok));
      output.push('OK');
    }
  } else if (cmd === 'WITHDRAW') {
    const name = parts[1];
    const amtTok = parts[2];
    if (!accounts.has(name)) {
      output.push('ERR unknown');
    } else if (!isPositiveInteger(amtTok)) {
      output.push('ERR amount');
    } else {
      const amt = Number(amtTok);
      if (accounts.get(name) < amt) {
        output.push('ERR insufficient');
      } else {
        accounts.set(name, accounts.get(name) - amt);
        output.push('OK');
      }
    }
  } else if (cmd === 'TRANSFER') {
    const from = parts[1];
    const to = parts[2];
    const amtTok = parts[3];
    if (!accounts.has(from) || !accounts.has(to)) {
      output.push('ERR unknown');
    } else if (from === to) {
      output.push('ERR self');
    } else if (!isPositiveInteger(amtTok)) {
      output.push('ERR amount');
    } else {
      const amt = Number(amtTok);
      if (accounts.get(from) < amt) {
        output.push('ERR insufficient');
      } else {
        accounts.set(from, accounts.get(from) - amt);
        accounts.set(to, accounts.get(to) + amt);
        output.push('OK');
      }
    }
  } else if (cmd === 'BALANCE') {
    const name = parts[1];
    if (!accounts.has(name)) {
      output.push('ERR unknown');
    } else {
      output.push(String(accounts.get(name)));
    }
  }
}

let total = 0;
for (const v of accounts.values()) total += v;
output.push('TOTAL ' + total);

process.stdout.write(output.join('\n') + '\n');

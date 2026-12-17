const fs = require('fs');

const input = fs.readFileSync(0, 'utf8');
const lines = input.split('\n');

const accounts = new Map();

function isPositiveInteger(tok) {
  if (typeof tok !== 'string' || tok.length === 0) return false;
  if (!/^\d+$/.test(tok)) return false;
  const n = Number(tok);
  return Number.isSafeInteger(n) && n > 0;
}

const out = [];

for (const rawLine of lines) {
  const line = rawLine.trim();
  if (line === '') continue;
  const parts = line.split(/\s+/);
  const cmd = parts[0];

  if (cmd === 'OPEN') {
    const name = parts[1];
    if (accounts.has(name)) {
      out.push('ERR exists');
    } else {
      accounts.set(name, 0);
      out.push('OK');
    }
  } else if (cmd === 'DEPOSIT') {
    const name = parts[1];
    const amtTok = parts[2];
    if (!accounts.has(name)) {
      out.push('ERR unknown');
    } else if (!isPositiveInteger(amtTok)) {
      out.push('ERR amount');
    } else {
      accounts.set(name, accounts.get(name) + Number(amtTok));
      out.push('OK');
    }
  } else if (cmd === 'WITHDRAW') {
    const name = parts[1];
    const amtTok = parts[2];
    if (!accounts.has(name)) {
      out.push('ERR unknown');
    } else if (!isPositiveInteger(amtTok)) {
      out.push('ERR amount');
    } else if (accounts.get(name) < Number(amtTok)) {
      out.push('ERR insufficient');
    } else {
      accounts.set(name, accounts.get(name) - Number(amtTok));
      out.push('OK');
    }
  } else if (cmd === 'TRANSFER') {
    const from = parts[1];
    const to = parts[2];
    const amtTok = parts[3];
    if (!accounts.has(from) || !accounts.has(to)) {
      out.push('ERR unknown');
    } else if (from === to) {
      out.push('ERR self');
    } else if (!isPositiveInteger(amtTok)) {
      out.push('ERR amount');
    } else if (accounts.get(from) < Number(amtTok)) {
      out.push('ERR insufficient');
    } else {
      accounts.set(from, accounts.get(from) - Number(amtTok));
      accounts.set(to, accounts.get(to) + Number(amtTok));
      out.push('OK');
    }
  } else if (cmd === 'BALANCE') {
    const name = parts[1];
    if (!accounts.has(name)) {
      out.push('ERR unknown');
    } else {
      out.push(String(accounts.get(name)));
    }
  }
}

let total = 0;
for (const v of accounts.values()) total += v;
out.push('TOTAL ' + total);

process.stdout.write(out.join('\n') + '\n');

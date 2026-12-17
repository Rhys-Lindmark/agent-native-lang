import * as readline from 'readline';

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

interface Account {
  balance: number;
}

const accounts: Map<string, Account> = new Map();
let totalOutput: string[] = [];

function parseAmount(token: string): number | null {
  // Check if it's a valid integer token (no spaces, but we already split by whitespace)
  // Must be an integer. AMT is an integer token.
  // We need to check if it's a positive integer for the error case later, 
  // but here we just parse it. If it's not a valid number at all, the spec says "AMT is an integer token".
  // The error `ERR amount` covers "AMT is not a positive integer (zero or negative)".
  // It implies that if it's not even an integer, it might also be ERR amount? 
  // Let's look closely: "AMT is an integer token". This suggests the input format guarantees it looks like an integer?
  // However, robustly, if it's not a number, it's definitely not a positive integer.
  
  if (!/^-?\d+$/.test(token)) {
    return null; // Not an integer
  }
  const num = parseInt(token, 10);
  return num;
}

function processCommand(line: string): void {
  const trimmed = line.trim();
  if (trimmed === '') {
    return;
  }

  const parts = trimmed.split(/\s+/);
  if (parts.length < 2) {
    // Invalid command structure, but spec doesn't explicitly cover malformed lines other than blank.
    // Assuming well-formed commands per spec description.
    return;
  }

  const cmd = parts[0];
  
  let name1: string | undefined;
  let name2: string | undefined;
  let amtToken: string | undefined;

  switch (cmd) {
    case 'OPEN':
      name1 = parts[1];
      handleOpen(name1);
      break;
    case 'DEPOSIT':
      name1 = parts[1];
      amtToken = parts[2];
      handleDeposit(name1, amtToken);
      break;
    case 'WITHDRAW':
      name1 = parts[1];
      amtToken = parts[2];
      handleWithdraw(name1, amtToken);
      break;
    case 'TRANSFER':
      name1 = parts[1];
      name2 = parts[2];
      amtToken = parts[3];
      handleTransfer(name1, name2, amtToken);
      break;
    case 'BALANCE':
      name1 = parts[1];
      handleBalance(name1);
      break;
    default:
      // Unknown command? Spec doesn't say. Ignore or print nothing? 
      // "print one result line per command". If command is unknown, maybe it's invalid input.
      // Given strict tests, likely only valid commands are sent.
      break;
  }
}

function handleOpen(name: string): void {
  if (accounts.has(name)) {
    totalOutput.push('ERR exists');
    return;
  }
  accounts.set(name, { balance: 0 });
  totalOutput.push('OK');
}

function handleDeposit(name: string, amtToken: string | undefined): void {
  if (!amtToken) {
    totalOutput.push('ERR amount'); // Malformed
    return;
  }

  // Check existence first
  if (!accounts.has(name)) {
    totalOutput.push('ERR unknown');
    return;
  }

  const amt = parseAmount(amtToken);
  
  // Check amount validity: must be positive integer
  if (amt === null || amt <= 0) {
    totalOutput.push('ERR amount');
    return;
  }

  const account = accounts.get(name)!;
  account.balance += amt;
  totalOutput.push('OK');
}

function handleWithdraw(name: string, amtToken: string | undefined): void {
  if (!amtToken) {
    totalOutput.push('ERR amount');
    return;
  }

  if (!accounts.has(name)) {
    totalOutput.push('ERR unknown');
    return;
  }

  const amt = parseAmount(amtToken);
  
  if (amt === null || amt <= 0) {
    totalOutput.push('ERR amount');
    return;
  }

  const account = accounts.get(name)!;
  
  if (account.balance < amt) {
    totalOutput.push('ERR insufficient');
    return;
  }

  account.balance -= amt;
  totalOutput.push('OK');
}

function handleTransfer(fromName: string, toName: string, amtToken: string | undefined): void {
  if (!amtToken) {
    totalOutput.push('ERR amount');
    return;
  }

  // Check existence of both accounts
  if (!accounts.has(fromName) || !accounts.has(toName)) {
    totalOutput.push('ERR unknown');
    return;
  }

  // Check self transfer
  if (fromName === toName) {
    totalOutput.push('ERR self');
    return;
  }

  const amt = parseAmount(amtToken);
  
  if (amt === null || amt <= 0) {
    totalOutput.push('ERR amount');
    return;
  }

  const fromAccount = accounts.get(fromName)!;
  const toAccount = accounts.get(toName)!;

  if (fromAccount.balance < amt) {
    totalOutput.push('ERR insufficient');
    return;
  }

  fromAccount.balance -= amt;
  toAccount.balance += amt;
  totalOutput.push('OK');
}

function handleBalance(name: string): void {
  if (!accounts.has(name)) {
    totalOutput.push('ERR unknown');
    return;
  }
  
  const account = accounts.get(name)!;
  totalOutput.push(account.balance.toString());
}

rl.on('line', (line: string) => {
  processCommand(line);
});

rl.on('close', () => {
  // Calculate total sum of balances
  let sum = 0;
  for (const account of accounts.values()) {
    sum += account.balance;
  }
  
  // Print all results followed by TOTAL
  for (const out of totalOutput) {
    console.log(out);
  }
  console.log(`TOTAL ${sum}`);
  
  process.exit(0);
});

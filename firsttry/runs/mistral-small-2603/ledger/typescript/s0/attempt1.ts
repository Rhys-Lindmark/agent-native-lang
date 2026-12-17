// @ts-check
import { stdin, stdout } from 'node:process';

type Account = { balance: number };

const accounts = new Map<string, Account>();

function main() {
    let input = '';
    stdin.setEncoding('utf8');

    stdin.on('data', (chunk) => {
        input += chunk;
    });

    stdin.on('end', () => {
        const lines = input.split('\n').filter(line => line.trim() !== '');
        for (const line of lines) {
            processCommand(line);
        }
        printTotal();
        stdout.end();
    });
}

function processCommand(line: string) {
    const tokens = line.split(/\s+/);
    const cmd = tokens[0];

    try {
        switch (cmd) {
            case 'OPEN':
                handleOpen(tokens);
                break;
            case 'DEPOSIT':
                handleDeposit(tokens);
                break;
            case 'WITHDRAW':
                handleWithdraw(tokens);
                break;
            case 'TRANSFER':
                handleTransfer(tokens);
                break;
            case 'BALANCE':
                handleBalance(tokens);
                break;
            default:
                stdout.write('ERR unknown\n');
        }
    } catch (err) {
        stdout.write(`${err}\n`);
    }
}

function handleOpen(tokens: string[]) {
    if (tokens.length !== 2) {
        throw 'ERR unknown';
    }
    const name = tokens[1];
    if (accounts.has(name)) {
        throw 'ERR exists';
    }
    accounts.set(name, { balance: 0 });
    stdout.write('OK\n');
}

function handleDeposit(tokens: string[]) {
    if (tokens.length !== 3) {
        throw 'ERR unknown';
    }
    const name = tokens[1];
    const amt = parseInt(tokens[2], 10);
    if (isNaN(amt) || amt <= 0) {
        throw 'ERR amount';
    }
    if (!accounts.has(name)) {
        throw 'ERR unknown';
    }
    accounts.get(name)!.balance += amt;
    stdout.write('OK\n');
}

function handleWithdraw(tokens: string[]) {
    if (tokens.length !== 3) {
        throw 'ERR unknown';
    }
    const name = tokens[1];
    const amt = parseInt(tokens[2], 10);
    if (isNaN(amt) || amt <= 0) {
        throw 'ERR amount';
    }
    if (!accounts.has(name)) {
        throw 'ERR unknown';
    }
    const account = accounts.get(name)!;
    if (account.balance < amt) {
        throw 'ERR insufficient';
    }
    account.balance -= amt;
    stdout.write('OK\n');
}

function handleTransfer(tokens: string[]) {
    if (tokens.length !== 4) {
        throw 'ERR unknown';
    }
    const from = tokens[1];
    const to = tokens[2];
    const amt = parseInt(tokens[3], 10);
    if (isNaN(amt) || amt <= 0) {
        throw 'ERR amount';
    }
    if (!accounts.has(from) || !accounts.has(to)) {
        throw 'ERR unknown';
    }
    if (from === to) {
        throw 'ERR self';
    }
    const fromAccount = accounts.get(from)!;
    if (fromAccount.balance < amt) {
        throw 'ERR insufficient';
    }
    fromAccount.balance -= amt;
    accounts.get(to)!.balance += amt;
    stdout.write('OK\n');
}

function handleBalance(tokens: string[]) {
    if (tokens.length !== 2) {
        throw 'ERR unknown';
    }
    const name = tokens[1];
    if (!accounts.has(name)) {
        throw 'ERR unknown';
    }
    stdout.write(`${accounts.get(name)!.balance}\n`);
}

function printTotal() {
    let total = 0;
    for (const account of accounts.values()) {
        total += account.balance;
    }
    stdout.write(`TOTAL ${total}\n`);
}

main();

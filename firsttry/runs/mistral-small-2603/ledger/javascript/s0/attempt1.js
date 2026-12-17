const fs = require('fs');

const accounts = {};

function processCommand(line) {
    const parts = line.trim().split(/\s+/);
    if (parts.length === 0) return null;

    const command = parts[0];
    const params = parts.slice(1);

    switch (command) {
        case 'OPEN':
            return handleOpen(params);
        case 'DEPOSIT':
            return handleDeposit(params);
        case 'WITHDRAW':
            return handleWithdraw(params);
        case 'TRANSFER':
            return handleTransfer(params);
        case 'BALANCE':
            return handleBalance(params);
        default:
            return 'ERR unknown';
    }
}

function handleOpen([name]) {
    if (accounts[name] !== undefined) {
        return 'ERR exists';
    }
    accounts[name] = 0;
    return 'OK';
}

function handleDeposit([name, amtStr]) {
    if (accounts[name] === undefined) return 'ERR unknown';
    const amt = parseInt(amtStr, 10);
    if (isNaN(amt) || amt <= 0) return 'ERR amount';
    accounts[name] += amt;
    return 'OK';
}

function handleWithdraw([name, amtStr]) {
    if (accounts[name] === undefined) return 'ERR unknown';
    const amt = parseInt(amtStr, 10);
    if (isNaN(amt) || amt <= 0) return 'ERR amount';
    if (accounts[name] < amt) return 'ERR insufficient';
    accounts[name] -= amt;
    return 'OK';
}

function handleTransfer([from, to, amtStr]) {
    if (accounts[from] === undefined || accounts[to] === undefined) return 'ERR unknown';
    if (from === to) return 'ERR self';
    const amt = parseInt(amtStr, 10);
    if (isNaN(amt) || amt <= 0) return 'ERR amount';
    if (accounts[from] < amt) return 'ERR insufficient';
    accounts[from] -= amt;
    accounts[to] += amt;
    return 'OK';
}

function handleBalance([name]) {
    if (accounts[name] === undefined) return 'ERR unknown';
    return accounts[name].toString();
}

function getTotal() {
    return Object.values(accounts).reduce((sum, bal) => sum + bal, 0);
}

function main() {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split('\n');

    const output = [];
    for (const line of lines) {
        if (line.trim() === '') continue;
        const result = processCommand(line);
        if (result !== null) {
            output.push(result);
        }
    }
    output.push(`TOTAL ${getTotal()}`);
    console.log(output.join('\n'));
}

main();

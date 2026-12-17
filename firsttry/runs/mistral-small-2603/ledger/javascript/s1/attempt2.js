const fs = require('fs');

const accounts = Object.create(null);

function handleCommand(line) {
    const parts = line.trim().split(/\s+/);
    if (parts.length === 0) return null;

    const cmd = parts[0];
    const args = parts.slice(1);

    // Helper to check if amount is positive integer
    function isValidAmount(str) {
        const num = parseInt(str, 10);
        return Number.isInteger(num) && num > 0;
    }

    // Helper to check if account exists
    function accountExists(name) {
        return accounts.hasOwnProperty(name);
    }

    try {
        switch (cmd) {
            case 'OPEN':
                if (args.length !== 1) return 'ERR';
                if (accountExists(args[0])) return 'ERR exists';
                accounts[args[0]] = 0;
                return 'OK';

            case 'DEPOSIT':
                if (args.length !== 2) return 'ERR';
                if (!accountExists(args[0])) return 'ERR unknown';
                if (!isValidAmount(args[1])) return 'ERR amount';
                accounts[args[0]] += parseInt(args[1], 10);
                return 'OK';

            case 'WITHDRAW':
                if (args.length !== 2) return 'ERR';
                if (!accountExists(args[0])) return 'ERR unknown';
                if (!isValidAmount(args[1])) return 'ERR amount';
                if (accounts[args[0]] < parseInt(args[1], 10)) return 'ERR insufficient';
                accounts[args[0]] -= parseInt(args[1], 10);
                return 'OK';

            case 'TRANSFER':
                if (args.length !== 3) return 'ERR';
                if (!accountExists(args[0]) || !accountExists(args[1])) return 'ERR unknown';
                if (args[0] === args[1]) return 'ERR self';
                if (!isValidAmount(args[2])) return 'ERR amount';
                const amount = parseInt(args[2], 10);
                if (accounts[args[0]] < amount) return 'ERR insufficient';
                accounts[args[0]] -= amount;
                accounts[args[1]] += amount;
                return 'OK';

            case 'BALANCE':
                if (args.length !== 1) return 'ERR';
                if (!accountExists(args[0])) return 'ERR unknown';
                return accounts[args[0]].toString();

            default:
                return 'ERR';
        }
    } catch (e) {
        return 'ERR';
    }
}

function main() {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split('\n');

    for (const line of lines) {
        if (line.trim() === '') continue;

        const result = handleCommand(line);
        console.log(result);
    }

    const total = Object.values(accounts).reduce((sum, balance) => sum + balance, 0);
    console.log(`TOTAL ${total}`);
}

main();

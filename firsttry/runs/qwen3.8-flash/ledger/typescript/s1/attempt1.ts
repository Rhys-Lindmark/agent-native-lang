import * as readline from 'readline';

interface Account {
    balance: number;
}

const accounts = new Map<string, Account>();

function parseInteger(s: string): number | null {
    // Check if it's a valid integer token (optional sign, digits)
    const regex = /^[+-]?\d+$/;
    if (!regex.test(s)) {
        return null;
    }
    const val = parseInt(s, 10);
    if (isNaN(val)) {
        return null;
    }
    return val;
}

function processCommand(line: string): void {
    const trimmed = line.trim();
    if (trimmed === '') {
        return;
    }

    const parts = trimmed.split(/\s+/);
    if (parts.length === 0) {
        return;
    }

    const command = parts[0];
    let outputLine = "";

    switch (command) {
        case "OPEN": {
            if (parts.length < 2) {
                // Invalid format, but spec says names are non-empty tokens. 
                // If missing name, we might treat as unknown or error? 
                // Spec doesn't explicitly cover malformed commands other than the listed errors.
                // Assuming well-formed commands for now, but let's be safe.
                // If no name, it's effectively an OPEN with no name. 
                // Let's assume standard behavior: check existence first if name provided.
                // If no name provided, it's likely an invalid input. 
                // However, tests usually provide valid structure. 
                // Let's assume at least 2 parts for OPEN.
                console.log("ERR unknown"); // Fallback, though unlikely
                return;
            }
            const name = parts[1];
            if (accounts.has(name)) {
                console.log("ERR exists");
            } else {
                accounts.set(name, { balance: 0 });
                console.log("OK");
            }
            break;
        }

        case "DEPOSIT": {
            if (parts.length < 3) {
                console.log("ERR unknown");
                return;
            }
            const name = parts[1];
            const amtStr = parts[2];
            
            // Order of checks:
            // 1. ERR exists (N/A for DEPOSIT)
            // 2. ERR unknown
            if (!accounts.has(name)) {
                console.log("ERR unknown");
                return;
            }
            
            // 3. ERR self (N/A)
            // 4. ERR amount
            const amt = parseInteger(amtStr);
            if (amt === null || amt <= 0) {
                console.log("ERR amount");
                return;
            }

            // Apply
            const account = accounts.get(name)!;
            account.balance += amt;
            console.log("OK");
            break;
        }

        case "WITHDRAW": {
            if (parts.length < 3) {
                console.log("ERR unknown");
                return;
            }
            const name = parts[1];
            const amtStr = parts[2];

            // 1. ERR exists (N/A)
            // 2. ERR unknown
            if (!accounts.has(name)) {
                console.log("ERR unknown");
                return;
            }

            // 3. ERR self (N/A)
            // 4. ERR amount
            const amt = parseInteger(amtStr);
            if (amt === null || amt <= 0) {
                console.log("ERR amount");
                return;
            }

            // 5. ERR insufficient
            const account = accounts.get(name)!;
            if (account.balance < amt) {
                console.log("ERR insufficient");
                return;
            }

            // Apply
            account.balance -= amt;
            console.log("OK");
            break;
        }

        case "TRANSFER": {
            if (parts.length < 4) {
                console.log("ERR unknown");
                return;
            }
            const fromName = parts[1];
            const toName = parts[2];
            const amtStr = parts[3];

            // 1. ERR exists (N/A)
            // 2. ERR unknown (either one)
            const fromExists = accounts.has(fromName);
            const toExists = accounts.has(toName);
            if (!fromExists || !toExists) {
                console.log("ERR unknown");
                return;
            }

            // 3. ERR self
            if (fromName === toName) {
                console.log("ERR self");
                return;
            }

            // 4. ERR amount
            const amt = parseInteger(amtStr);
            if (amt === null || amt <= 0) {
                console.log("ERR amount");
                return;
            }

            // 5. ERR insufficient
            const fromAccount = accounts.get(fromName)!;
            if (fromAccount.balance < amt) {
                console.log("ERR insufficient");
                return;
            }

            // Apply
            const toAccount = accounts.get(toName)!;
            fromAccount.balance -= amt;
            toAccount.balance += amt;
            console.log("OK");
            break;
        }

        case "BALANCE": {
            if (parts.length < 2) {
                console.log("ERR unknown");
                return;
            }
            const name = parts[1];

            // 1. ERR exists (N/A)
            // 2. ERR unknown
            if (!accounts.has(name)) {
                console.log("ERR unknown");
                return;
            }

            // 3. ERR self (N/A)
            // 4. ERR amount (N/A)
            // 5. ERR insufficient (N/A)
            
            const account = accounts.get(name)!;
            console.log(account.balance.toString());
            break;
        }

        default: {
            // Unknown command type? Spec doesn't define. 
            // Ignoring or printing error? 
            // "Read commands... print one result line per command".
            // If it's not a known command, maybe it shouldn't happen in tests.
            // But to be safe, if it matches no pattern, what should we do?
            // The prompt implies specific commands. 
            // Let's assume only these commands appear.
            break;
        }
    }
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    for await (const line of rl) {
        processCommand(line);
    }

    let total = 0;
    for (const account of accounts.values()) {
        total += account.balance;
    }
    console.log(`TOTAL ${total}`);
}

main().catch(() => {});

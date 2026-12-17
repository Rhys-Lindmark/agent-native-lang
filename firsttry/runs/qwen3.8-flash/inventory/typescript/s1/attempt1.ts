import * as readline from 'readline';

interface Order {
    sku: string;
    qty: number;
    status: 'reserved' | 'shipped' | 'cancelled';
}

const stock = new Map<string, number>(); // sku -> total units added
const reservedQty = new Map<string, number>(); // sku -> units held by active reservations
const orders = new Map<string, Order>(); // order id -> order details

function isValidPositiveInteger(s: string): boolean {
    if (!s || s.length === 0) return false;
    // Must be all digits
    if (!/^\d+$/.test(s)) return false;
    // No leading zero unless it's just "0", but 0 is not positive
    if (s.startsWith('0')) return false;
    // Must be positive integer > 0
    const num = parseInt(s, 10);
    return num > 0;
}

function processCommand(line: string): string | null {
    const trimmed = line.trim();
    if (trimmed === '') {
        return null; // skip blank lines
    }

    const tokens = trimmed.split(/\s+/);
    const cmd = tokens[0];

    switch (cmd) {
        case 'ADD': {
            if (tokens.length !== 3) {
                return 'ERR bad command';
            }
            const sku = tokens[1];
            const qStr = tokens[2];

            if (!isValidPositiveInteger(qStr)) {
                return 'ERR qty';
            }
            const q = parseInt(qStr, 10);

            const currentStock = stock.get(sku) ?? 0;
            stock.set(sku, currentStock + q);
            // Initialize reservedQty for this sku if not present
            if (!reservedQty.has(sku)) {
                reservedQty.set(sku, 0);
            }

            return 'OK';
        }

        case 'RESERVE': {
            if (tokens.length !== 4) {
                return 'ERR bad command';
            }
            const orderId = tokens[1];
            const sku = tokens[2];
            const qStr = tokens[3];

            // Check if order id already exists
            if (orders.has(orderId)) {
                return 'ERR order exists';
            }

            // Check qty validity
            if (!isValidPositiveInteger(qStr)) {
                return 'ERR qty';
            }
            const q = parseInt(qStr, 10);

            // Check if sku exists (was ever added)
            if (!stock.has(sku)) {
                return 'ERR unknown sku';
            }

            // Check availability
            const totalStock = stock.get(sku)!;
            const held = reservedQty.get(sku) ?? 0;
            const available = totalStock - held;

            if (q > available) {
                return 'ERR insufficient';
            }

            // Create reservation
            const order: Order = {
                sku,
                qty: q,
                status: 'reserved'
            };
            orders.set(orderId, order);
            reservedQty.set(sku, held + q);

            return 'OK';
        }

        case 'SHIP': {
            if (tokens.length !== 2) {
                return 'ERR bad command';
            }
            const orderId = tokens[1];

            if (!orders.has(orderId)) {
                return 'ERR unknown order';
            }

            const order = orders.get(orderId)!;
            if (order.status !== 'reserved') {
                return 'ERR not reserved';
            }

            // Ship: remove from stock and from reserved
            const sku = order.sku;
            const q = order.qty;

            const totalStock = stock.get(sku)!;
            stock.set(sku, totalStock - q);

            const held = reservedQty.get(sku)!;
            reservedQty.set(sku, held - q);

            order.status = 'shipped';
            return 'OK';
        }

        case 'CANCEL': {
            if (tokens.length !== 2) {
                return 'ERR bad command';
            }
            const orderId = tokens[1];

            if (!orders.has(orderId)) {
                return 'ERR unknown order';
            }

            const order = orders.get(orderId)!;
            if (order.status !== 'reserved') {
                return 'ERR not reserved';
            }

            // Cancel: release reserved units back to available
            const sku = order.sku;
            const q = order.qty;

            const held = reservedQty.get(sku)!;
            reservedQty.set(sku, held - q);

            order.status = 'cancelled';
            return 'OK';
        }

        case 'STOCK': {
            if (tokens.length !== 2) {
                return 'ERR bad command';
            }
            const sku = tokens[1];

            if (!stock.has(sku)) {
                return 'ERR unknown sku';
            }

            const totalStock = stock.get(sku)!;
            const held = reservedQty.get(sku) ?? 0;
            const available = totalStock - held;

            return `${available} ${held}`;
        }

        default:
            return 'ERR bad command';
    }
}

async function main(): Promise<void> {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout,
        terminal: false
    });

    for await (const line of rl) {
        const result = processCommand(line);
        if (result !== null) {
            console.log(result);
        }
    }

    process.exit(0);
}

main().catch(() => {
    process.exit(0);
});

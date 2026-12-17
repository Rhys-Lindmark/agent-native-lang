// Warehouse stock tracker with order reservations
// Compiled with: tsc --strict --target es2022 --module nodenext

import * as readline from 'readline';

interface Order {
    sku: string;
    qty: number;
    status: 'reserved' | 'shipped' | 'cancelled';
}

const stock = new Map<string, number>(); // total units added per SKU (minus shipped)
const orders = new Map<string, Order>(); // order id -> order details

function isValidQty(s: string): boolean {
    if (s.length === 0) return false;
    // Must be positive integer without leading zero or sign
    if (!/^[1-9][0-9]*$/.test(s)) return false;
    const n = parseInt(s, 10);
    return n > 0;
}

function getReserved(sku: string): number {
    let reserved = 0;
    for (const order of orders.values()) {
        if (order.sku === sku && order.status === 'reserved') {
            reserved += order.qty;
        }
    }
    return reserved;
}

function getAvailable(sku: string): number {
    const total = stock.get(sku) ?? 0;
    const reserved = getReserved(sku);
    return total - reserved;
}

function processCommand(line: string): string {
    const tokens = line.trim().split(/\s+/);
    
    if (tokens.length === 0 || (tokens.length === 1 && tokens[0] === '')) {
        return ''; // skip blank lines
    }

    const cmd = tokens[0];

    switch (cmd) {
        case 'ADD': {
            if (tokens.length !== 3) {
                return 'ERR bad command';
            }
            const sku = tokens[1];
            const qtyStr = tokens[2];
            if (!isValidQty(qtyStr)) {
                return 'ERR qty';
            }
            const qty = parseInt(qtyStr, 10);
            stock.set(sku, (stock.get(sku) ?? 0) + qty);
            return 'OK';
        }

        case 'RESERVE': {
            if (tokens.length !== 4) {
                return 'ERR bad command';
            }
            const orderId = tokens[1];
            const sku = tokens[2];
            const qtyStr = tokens[3];

            // Check order exists first
            if (orders.has(orderId)) {
                return 'ERR order exists';
            }

            // Then check qty validity
            if (!isValidQty(qtyStr)) {
                return 'ERR qty';
            }
            const qty = parseInt(qtyStr, 10);

            // Then check unknown sku
            if (!stock.has(sku)) {
                return 'ERR unknown sku';
            }

            // Then check insufficient
            const available = getAvailable(sku);
            if (qty > available) {
                return 'ERR insufficient';
            }

            orders.set(orderId, { sku, qty, status: 'reserved' });
            return 'OK';
        }

        case 'SHIP': {
            if (tokens.length !== 2) {
                return 'ERR bad command';
            }
            const orderId = tokens[1];
            const order = orders.get(orderId);
            if (!order) {
                return 'ERR unknown order';
            }
            if (order.status !== 'reserved') {
                return 'ERR not reserved';
            }
            
            // Units leave stock
            order.status = 'shipped';
            const currentStock = stock.get(order.sku) ?? 0;
            stock.set(order.sku, currentStock - order.qty);
            
            return 'OK';
        }

        case 'CANCEL': {
            if (tokens.length !== 2) {
                return 'ERR bad command';
            }
            const orderId = tokens[1];
            const order = orders.get(orderId);
            if (!order) {
                return 'ERR unknown order';
            }
            if (order.status !== 'reserved') {
                return 'ERR not reserved';
            }
            // Units become available again (by changing status, not modifying stock total)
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
            const available = getAvailable(sku);
            const reserved = getReserved(sku);
            return `${available} ${reserved}`;
        }

        default:
            return 'ERR bad command';
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: undefined,
    terminal: false
});

rl.on('line', (line: string) => {
    const trimmed = line.trim();
    if (trimmed === '') {
        return;
    }
    const result = processCommand(trimmed);
    if (result !== '') {
        console.log(result);
    }
});

rl.on('close', () => {
    process.exit(0);
});

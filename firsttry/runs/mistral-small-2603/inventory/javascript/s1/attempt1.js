const fs = require('fs');

// Data structures
const stock = new Map(); // sku -> total quantity
const reserved = new Map(); // order -> { sku, quantity }
const shippedCancelled = new Set(); // order ids

function processLine(line) {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length === 0) return null;

    const command = tokens[0];

    try {
        switch (command) {
            case 'ADD':
                if (tokens.length !== 3) return 'ERR bad command';
                return handleAdd(tokens[1], tokens[2]);

            case 'RESERVE':
                if (tokens.length !== 4) return 'ERR bad command';
                return handleReserve(tokens[1], tokens[2], tokens[3]);

            case 'SHIP':
                if (tokens.length !== 2) return 'ERR bad command';
                return handleShip(tokens[1]);

            case 'CANCEL':
                if (tokens.length !== 2) return 'ERR bad command';
                return handleCancel(tokens[1]);

            case 'STOCK':
                if (tokens.length !== 2) return 'ERR bad command';
                return handleStock(tokens[1]);

            default:
                return 'ERR bad command';
        }
    } catch (e) {
        return 'ERR bad command';
    }
}

function handleAdd(sku, qtyStr) {
    if (!/^[1-9]\d*$/.test(qtyStr)) return 'ERR qty';

    const qty = parseInt(qtyStr, 10);
    const current = stock.get(sku) || 0;
    stock.set(sku, current + qty);
    return 'OK';
}

function handleReserve(order, sku, qtyStr) {
    if (!/^[1-9]\d*$/.test(qtyStr)) return 'ERR qty';
    if (reserved.has(order) || shippedCancelled.has(order)) return 'ERR order exists';
    if (!stock.has(sku)) return 'ERR unknown sku';

    const qty = parseInt(qtyStr, 10);
    const available = stock.get(sku) - (reserved.get(order)?.qty || 0);

    if (qty > available) return 'ERR insufficient';

    reserved.set(order, { sku, qty });
    return 'OK';
}

function handleShip(order) {
    if (!reserved.has(order)) return 'ERR unknown order';
    if (!shippedCancelled.has(order)) {
        const { sku, qty } = reserved.get(order);
        stock.set(sku, (stock.get(sku) || 0) + qty);
        reserved.delete(order);
        shippedCancelled.add(order);
    } else {
        return 'ERR not reserved';
    }
    return 'OK';
}

function handleCancel(order) {
    if (!reserved.has(order)) return 'ERR unknown order';
    if (!shippedCancelled.has(order)) {
        const { sku, qty } = reserved.get(order);
        stock.set(sku, (stock.get(sku) || 0) + qty);
        reserved.delete(order);
        shippedCancelled.add(order);
    } else {
        return 'ERR not reserved';
    }
    return 'OK';
}

function handleStock(sku) {
    if (!stock.has(sku)) return 'ERR unknown sku';

    let held = 0;
    for (const [order, { sku: s, qty }] of reserved) {
        if (s === sku) held += qty;
    }

    const available = stock.get(sku) - held;
    return `${available} ${held}`;
}

// Read from stdin
const readline = require('readline');
const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

rl.on('line', (line) => {
    const output = processLine(line);
    if (output !== null) {
        console.log(output);
    }
});

rl.on('close', () => {
    process.exit(0);
});

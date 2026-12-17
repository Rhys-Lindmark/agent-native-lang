const fs = require('fs');

// Data structures
const stock = new Map(); // sku -> total quantity
const reserved = new Map(); // order -> { sku, quantity }
const orderStatus = new Map(); // order -> status ('reserved', 'shipped', 'cancelled')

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
    if (orderStatus.has(order)) return 'ERR order exists';
    if (!stock.has(sku)) return 'ERR unknown sku';

    const qty = parseInt(qtyStr, 10);
    const available = stock.get(sku) - getHeldForSku(sku);

    if (qty > available) return 'ERR insufficient';

    reserved.set(order, { sku, qty });
    orderStatus.set(order, 'reserved');
    return 'OK';
}

function handleShip(order) {
    if (!orderStatus.has(order)) return 'ERR unknown order';
    if (orderStatus.get(order) !== 'reserved') return 'ERR not reserved';

    const { sku, qty } = reserved.get(order);
    stock.set(sku, (stock.get(sku) || 0) - qty);
    reserved.delete(order);
    orderStatus.set(order, 'shipped');
    return 'OK';
}

function handleCancel(order) {
    if (!orderStatus.has(order)) return 'ERR unknown order';
    if (orderStatus.get(order) !== 'reserved') return 'ERR not reserved';

    const { sku, qty } = reserved.get(order);
    stock.set(sku, (stock.get(sku) || 0) + qty);
    reserved.delete(order);
    orderStatus.set(order, 'cancelled');
    return 'OK';
}

function handleStock(sku) {
    if (!stock.has(sku)) return 'ERR unknown sku';

    return `${getAvailableForSku(sku)} ${getHeldForSku(sku)}`;
}

function getAvailableForSku(sku) {
    const total = stock.get(sku) || 0;
    const held = getHeldForSku(sku);
    return total - held;
}

function getHeldForSku(sku) {
    let held = 0;
    for (const [order, status] of orderStatus) {
        if (status === 'reserved' && reserved.get(order)?.sku === sku) {
            held += reserved.get(order).qty;
        }
    }
    return held;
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

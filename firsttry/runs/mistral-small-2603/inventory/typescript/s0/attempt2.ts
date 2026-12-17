type Order = { sku: string; qty: number; shipped: boolean };

const stock: Record<string, number> = {};
const orders: Record<string, Order> = {};

function main() {
    const input = require('node:process').stdin;
    const output = require('node:process').stdout;

    input.setEncoding('utf8');
    let remaining = '';

    input.on('data', (chunk: string) => {
        remaining += chunk;
        const lines = remaining.split('\n');
        remaining = lines.pop() || '';

        for (const line of lines) {
            if (line.trim() === '') continue;
            processLine(line, output);
        }
    });

    input.on('end', () => {
        if (remaining.trim() !== '') {
            processLine(remaining, output);
        }
    });
}

function processLine(line: string, output: NodeJS.WriteStream) {
    const tokens = line.trim().split(/\s+/);
    if (tokens.length === 0) return;

    const command = tokens[0];
    try {
        switch (command) {
            case 'ADD':
                processAdd(tokens, output);
                break;
            case 'RESERVE':
                processReserve(tokens, output);
                break;
            case 'SHIP':
                processShip(tokens, output);
                break;
            case 'CANCEL':
                processCancel(tokens, output);
                break;
            case 'STOCK':
                processStock(tokens, output);
                break;
            default:
                output.write('ERR bad command\n');
        }
    } catch (error) {
        if (error instanceof Error) {
            output.write(`ERR ${error.message}\n`);
        } else {
            output.write('ERR bad command\n');
        }
    }
}

function processAdd(tokens: string[], output: NodeJS.WriteStream) {
    if (tokens.length !== 3) throw new Error('bad command');

    const sku = tokens[1];
    const qtyStr = tokens[2];

    if (!/^[1-9]\d*$/.test(qtyStr)) throw new Error('qty');

    const qty = parseInt(qtyStr, 10);
    stock[sku] = (stock[sku] || 0) + qty;
    output.write('OK\n');
}

function processReserve(tokens: string[], output: NodeJS.WriteStream) {
    if (tokens.length !== 4) throw new Error('bad command');

    const order = tokens[1];
    const sku = tokens[2];
    const qtyStr = tokens[3];

    if (orders[order]) throw new Error('order exists');
    if (!/^[1-9]\d*$/.test(qtyStr)) throw new Error('qty');
    if (!stock.hasOwnProperty(sku)) throw new Error('unknown sku');

    const qty = parseInt(qtyStr, 10);
    const available = stock[sku] - getReservedQty(sku);
    if (qty > available) throw new Error('insufficient');

    orders[order] = { sku, qty, shipped: false };
    output.write('OK\n');
}

function processShip(tokens: string[], output: NodeJS.WriteStream) {
    if (tokens.length !== 2) throw new Error('bad command');

    const order = tokens[1];
    if (!orders[order]) throw new Error('unknown order');
    if (orders[order].shipped) throw new Error('not reserved');

    const { sku, qty } = orders[order];
    stock[sku] -= qty;
    orders[order].shipped = true;
    output.write('OK\n');
}

function processCancel(tokens: string[], output: NodeJS.WriteStream) {
    if (tokens.length !== 2) throw new Error('bad command');

    const order = tokens[1];
    if (!orders[order]) throw new Error('unknown order');
    if (orders[order].shipped) throw new Error('not reserved');

    orders[order].shipped = true; // Mark as shipped to prevent reuse
    output.write('OK\n');
}

function processStock(tokens: string[], output: NodeJS.WriteStream) {
    if (tokens.length !== 2) throw new Error('bad command');

    const sku = tokens[1];
    if (!stock.hasOwnProperty(sku)) throw new Error('unknown sku');

    const available = stock[sku] - getReservedQty(sku);
    output.write(`${available} ${getReservedQty(sku)}\n`);
}

function getReservedQty(sku: string): number {
    let reserved = 0;
    for (const order of Object.values(orders)) {
        if (!order.shipped && order.sku === sku) {
            reserved += order.qty;
        }
    }
    return reserved;
}

main();

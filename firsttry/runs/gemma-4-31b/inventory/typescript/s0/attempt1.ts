import * as readline from 'node:readline';

/**
 * Warehouse Stock Management System
 * Constraints: Node 22, TS 5.9, CommonJS, strict mode.
 */

interface Order {
    sku: string;
    qty: number;
    status: 'RESERVED' | 'SHIPPED' | 'CANCELLED';
}

interface StockItem {
    total: number;
    reserved: number;
}

const stockMap = new Map<string, StockItem>();
const ordersMap = new Map<string, Order>();

function isPositiveInteger(s: string): boolean {
    if (s.length === 0) return false;
    if (s[0] === '0') return false;
    for (let i = 0; i < s.length; i++) {
        if (s[i] < '0' || s[i] > '9') return false;
    }
    return true;
}

function processCommand(line: string): string {
    const tokens = line.trim().split(/\s+/).filter(t => t.length > 0);
    if (tokens.length === 0) return ""; // Skip blank lines

    const cmd = tokens[0];

    if (cmd === 'ADD') {
        if (tokens.length !== 3) return "ERR bad command";
        const sku = tokens[1];
        const qStr = tokens[2];
        if (!isPositiveInteger(qStr)) return "ERR qty";
        const q = parseInt(qStr, 10);

        const item = stockMap.get(sku) || { total: 0, reserved: 0 };
        item.total += q;
        stockMap.set(sku, item);
        return "OK";
    } 
    
    else if (cmd === 'RESERVE') {
        if (tokens.length !== 4) return "ERR bad command";
        const orderId = tokens[1];
        const sku = tokens[2];
        const qStr = tokens[3];

        if (ordersMap.has(orderId)) return "ERR order exists";
        if (!isPositiveInteger(qStr)) return "ERR qty";
        const q = parseInt(qStr, 10);
        
        const item = stockMap.get(sku);
        if (!item) return "ERR unknown sku";
        
        const available = item.total - item.reserved;
        if (q > available) return "ERR insufficient";

        item.reserved += q;
        ordersMap.set(orderId, { sku, qty: q, status: 'RESERVED' });
        return "OK";
    } 
    
    else if (cmd === 'SHIP') {
        if (tokens.length !== 2) return "ERR bad command";
        const orderId = tokens[1];
        const order = ordersMap.get(orderId);
        
        if (!order) return "ERR unknown order";
        if (order.status !== 'RESERVED') return "ERR not reserved";

        const item = stockMap.get(order.sku)!;
        item.total -= order.qty;
        item.reserved -= order.qty;
        order.status = 'SHIPPED';
        return "OK";
    } 
    
    else if (cmd === 'CANCEL') {
        if (tokens.length !== 2) return "ERR bad command";
        const orderId = tokens[1];
        const order = ordersMap.get(orderId);

        if (!order) return "ERR unknown order";
        if (order.status !== 'RESERVED') return "ERR not reserved";

        const item = stockMap.get(order.sku)!;
        item.reserved -= order.qty;
        order.status = 'CANCELLED';
        return "OK";
    } 
    
    else if (cmd === 'STOCK') {
        if (tokens.length !== 2) return "ERR bad command";
        const sku = tokens[1];
        const item = stockMap.get(sku);
        if (!item) return "ERR unknown sku";
        
        const available = item.total - item.reserved;
        return `${available} ${item.reserved}`;
    } 
    
    else {
        return "ERR bad command";
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

rl.on('line', (line) => {
    if (line.trim() === "") return;
    const result = processCommand(line);
    if (result) {
        process.stdout.write(result + '\n');
    }
});

rl.on('close', () => {
    process.exit(0);
});

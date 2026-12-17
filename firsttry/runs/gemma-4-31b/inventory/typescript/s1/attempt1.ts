import * as readline from 'node:readline';

/**
 * Data structures to track stock and orders.
 * stock: maps SKU to total physical units currently in warehouse.
 * reserved: maps SKU to total units reserved across all active orders.
 * orders: maps OrderID to a map of SKU -> Quantity for that specific order.
 * orderStatus: tracks if an order ID has been used and if it is currently 'reserved', 'shipped', or 'cancelled'.
 */
const stock = new Map<string, number>();
const reserved = new Map<string, number>();
const orders = new Map<string, Map<string, number>>();
const orderStatus = new Map<string, 'reserved' | 'shipped' | 'cancelled'>();

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false,
});

function isPositiveInteger(qStr: string): boolean {
  if (!/^\d+$/.test(qStr)) return false;
  if (qStr.startsWith('0')) return false;
  const q = parseInt(qStr, 10);
  return q > 0;
}

rl.on('line', (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;

  const tokens = trimmed.split(/\s+/);
  const cmd = tokens[0];

  if (cmd === 'ADD') {
    if (tokens.length !== 3) {
      process.stdout.write('ERR bad command\n');
      return;
    }
    const sku = tokens[1];
    const qStr = tokens[2];
    if (!isPositiveInteger(qStr)) {
      process.stdout.write('ERR qty\n');
      return;
    }
    const q = parseInt(qStr, 10);
    stock.set(sku, (stock.get(sku) || 0) + q);
    process.stdout.write('OK\n');
  } else if (cmd === 'RESERVE') {
    if (tokens.length !== 4) {
      process.stdout.write('ERR bad command\n');
      return;
    }
    const orderId = tokens[1];
    const sku = tokens[2];
    const qStr = tokens[3];

    if (orderStatus.has(orderId)) {
      process.stdout.write('ERR order exists\n');
      return;
    }
    if (!isPositiveInteger(qStr)) {
      process.stdout.write('ERR qty\n');
      return;
    }
    if (!stock.has(sku)) {
      process.stdout.write('ERR unknown sku\n');
      return;
    }

    const q = parseInt(qStr, 10);
    const total = stock.get(sku)!;
    const res = reserved.get(sku) || 0;
    if (q > total - res) {
      process.stdout.write('ERR insufficient\n');
      return;
    }

    // Commit reservation
    reserved.set(sku, res + q);
    const orderItems = new Map<string, number>();
    orderItems.set(sku, q);
    orders.set(orderId, orderItems);
    orderStatus.set(orderId, 'reserved');
    process.stdout.write('OK\n');
  } else if (cmd === 'SHIP') {
    if (tokens.length !== 2) {
      process.stdout.write('ERR bad command\n');
      return;
    }
    const orderId = tokens[1];
    if (!orderStatus.has(orderId)) {
      process.stdout.write('ERR unknown order\n');
      return;
    }
    if (orderStatus.get(orderId) !== 'reserved') {
      process.stdout.write('ERR not reserved\n');
      return;
    }

    const items = orders.get(orderId)!;
    for (const [sku, q] of items) {
      stock.set(sku, stock.get(sku)! - q);
      reserved.set(sku, reserved.get(sku)! - q);
    }
    orderStatus.set(orderId, 'shipped');
    process.stdout.write('OK\n');
  } else if (cmd === 'CANCEL') {
    if (tokens.length !== 2) {
      process.stdout.write('ERR bad command\n');
      return;
    }
    const orderId = tokens[1];
    if (!orderStatus.has(orderId)) {
      process.stdout.write('ERR unknown order\n');
      return;
    }
    if (orderStatus.get(orderId) !== 'reserved') {
      process.stdout.write('ERR not reserved\n');
      return;
    }

    const items = orders.get(orderId)!;
    for (const [sku, q] of items) {
      reserved.set(sku, reserved.get(sku)! - q);
    }
    orderStatus.set(orderId, 'cancelled');
    process.stdout.write('OK\n');
  } else if (cmd === 'STOCK') {
    if (tokens.length !== 2) {
      process.stdout.write('ERR bad command\n');
      return;
    }
    const sku = tokens[1];
    if (!stock.has(sku)) {
      process.stdout.write('ERR unknown sku\n');
      return;
    }
    const total = stock.get(sku)!;
    const res = reserved.get(sku) || 0;
    process.stdout.write(`${total - res} ${res}\n`);
  } else {
    process.stdout.write('ERR bad command\n');
  }
});

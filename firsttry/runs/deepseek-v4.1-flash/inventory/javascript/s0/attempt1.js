'use strict';

const readline = require('readline');

const stock = new Map();      // sku -> total units in stock
const reserved = new Map();   // sku -> units held by reserved orders
const orders = new Map();     // order id -> { sku, qty, status } status: 'reserved' | 'shipped' | 'cancelled'

const QTY_RE = /^[1-9][0-9]*$/;

function available(sku) {
  const total = stock.get(sku) || 0;
  const held = reserved.get(sku) || 0;
  return total - held;
}

function handleLine(line) {
  const tokens = line.trim().split(/\s+/).filter(t => t.length > 0);
  if (tokens.length === 0) return null;
  const cmd = tokens[0];

  if (cmd === 'ADD') {
    if (tokens.length !== 3) return 'ERR bad command';
    const [, sku, q] = tokens;
    if (!QTY_RE.test(q)) return 'ERR qty';
    const qty = parseInt(q, 10);
    stock.set(sku, (stock.get(sku) || 0) + qty);
    return 'OK';
  }

  if (cmd === 'RESERVE') {
    if (tokens.length !== 4) return 'ERR bad command';
    const [, order, sku, q] = tokens;
    if (orders.has(order)) return 'ERR order exists';
    if (!QTY_RE.test(q)) return 'ERR qty';
    const qty = parseInt(q, 10);
    if (!stock.has(sku)) return 'ERR unknown sku';
    if (qty > available(sku)) return 'ERR insufficient';
    orders.set(order, { sku, qty, status: 'reserved' });
    reserved.set(sku, (reserved.get(sku) || 0) + qty);
    return 'OK';
  }

  if (cmd === 'SHIP' || cmd === 'CANCEL') {
    if (tokens.length !== 2) return 'ERR bad command';
    const [, order] = tokens;
    if (!orders.has(order)) return 'ERR unknown order';
    const o = orders.get(order);
    if (o.status !== 'reserved') return 'ERR not reserved';
    if (cmd === 'SHIP') {
      stock.set(o.sku, stock.get(o.sku) - o.qty);
      o.status = 'shipped';
    } else {
      o.status = 'cancelled';
    }
    reserved.set(o.sku, reserved.get(o.sku) - o.qty);
    return 'OK';
  }

  if (cmd === 'STOCK') {
    if (tokens.length !== 2) return 'ERR bad command';
    const [, sku] = tokens;
    if (!stock.has(sku)) return 'ERR unknown sku';
    return `${available(sku)} ${reserved.get(sku) || 0}`;
  }

  return 'ERR bad command';
}

const rl = readline.createInterface({ input: process.stdin, terminal: false });
rl.on('line', (line) => {
  const out = handleLine(line);
  if (out !== null) process.stdout.write(out + '\n');
});

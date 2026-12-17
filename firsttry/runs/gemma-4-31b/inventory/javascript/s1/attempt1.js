const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false
});

const stock = new Map(); // sku -> total_quantity
const reserved = new Map(); // sku -> total_reserved_quantity
const orders = new Map(); // orderId -> { sku, qty, status: 'reserved'|'shipped'|'cancelled' }
const usedOrderIds = new Set();

function isPositiveInteger(q) {
  if (!q) return false;
  // No leading zero, no sign, digits only, must be > 0
  if (q.length > 1 && q[0] === '0') return false;
  if (q[0] === '0') return false; // Handles "0" and "0..."
  if (!/^\d+$/.test(q)) return false;
  return parseInt(q, 10) > 0;
}

rl.on('line', (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;

  const tokens = trimmed.split(/\s+/);
  const cmd = tokens[0];

  if (cmd === 'ADD') {
    if (tokens.length !== 3) {
      console.log('ERR bad command');
      return;
    }
    const sku = tokens[1];
    const qStr = tokens[2];
    if (!isPositiveInteger(qStr)) {
      console.log('ERR qty');
      return;
    }
    const q = parseInt(qStr, 10);
    stock.set(sku, (stock.get(sku) || 0) + q);
    if (!reserved.has(sku)) reserved.set(sku, 0);
    console.log('OK');
  } 
  else if (cmd === 'RESERVE') {
    if (tokens.length !== 4) {
      console.log('ERR bad command');
      return;
    }
    const orderId = tokens[1];
    const sku = tokens[2];
    const qStr = tokens[3];

    if (usedOrderIds.has(orderId)) {
      console.log('ERR order exists');
      return;
    }
    if (!isPositiveInteger(qStr)) {
      console.log('ERR qty');
      return;
    }
    if (!stock.has(sku)) {
      console.log('ERR unknown sku');
      return;
    }
    const q = parseInt(qStr, 10);
    const available = stock.get(sku) - (reserved.get(sku) || 0);
    if (q > available) {
      console.log('ERR insufficient');
      return;
    }

    reserved.set(sku, (reserved.get(sku) || 0) + q);
    orders.set(orderId, { sku, qty: q, status: 'reserved' });
    usedOrderIds.add(orderId);
    console.log('OK');
  } 
  else if (cmd === 'SHIP') {
    if (tokens.length !== 2) {
      console.log('ERR bad command');
      return;
    }
    const orderId = tokens[1];
    if (!usedOrderIds.has(orderId)) {
      console.log('ERR unknown order');
      return;
    }
    const order = orders.get(orderId);
    if (order.status !== 'reserved') {
      console.log('ERR not reserved');
      return;
    }

    // Remove from total stock and from reservation pool
    stock.set(order.sku, stock.get(order.sku) - order.qty);
    reserved.set(order.sku, reserved.get(order.sku) - order.qty);
    order.status = 'shipped';
    console.log('OK');
  } 
  else if (cmd === 'CANCEL') {
    if (tokens.length !== 2) {
      console.log('ERR bad command');
      return;
    }
    const orderId = tokens[1];
    if (!usedOrderIds.has(orderId)) {
      console.log('ERR unknown order');
      return;
    }
    const order = orders.get(orderId);
    if (order.status !== 'reserved') {
      console.log('ERR not reserved');
      return;
    }

    // Order is cancelled, units return to available (remove from reservation)
    reserved.set(order.sku, reserved.get(order.sku) - order.qty);
    order.status = 'cancelled';
    console.log('OK');
  } 
  else if (cmd === 'STOCK') {
    if (tokens.length !== 2) {
      console.log('ERR bad command');
      return;
    }
    const sku = tokens[1];
    if (!stock.has(sku)) {
      console.log('ERR unknown sku');
      return;
    }
    const total = stock.get(sku);
    const res = reserved.get(sku) || 0;
    console.log(`${total - res} ${res}`);
  } 
  else {
    console.log('ERR bad command');
  }
});

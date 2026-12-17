const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  terminal: false
});

// Data structures
const stock = {}; // sku -> total_quantity
const reservations = {}; // sku -> total_reserved_quantity
const orders = {}; // orderId -> { sku, qty, status: 'reserved' | 'shipped' | 'cancelled' }
const orderHistory = new Set(); // Track all order IDs ever used

function isValidQty(qStr) {
  if (!qStr) return false;
  // Positive integer: no leading zeros, no signs, must be > 0
  if (!/^\d+$/.test(qStr)) return false;
  if (qStr.length > 1 && qStr[0] === '0') return false;
  if (qStr === '0') return false;
  return true;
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
    if (!isValidQty(qStr)) {
      console.log('ERR qty');
      return;
    }
    const q = parseInt(qStr, 10);
    stock[sku] = (stock[sku] || 0) + q;
    reservations[sku] = reservations[sku] || 0;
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

    if (orderHistory.has(orderId)) {
      console.log('ERR order exists');
      return;
    }
    if (!isValidQty(qStr)) {
      console.log('ERR qty');
      return;
    }
    if (!(sku in stock)) {
      console.log('ERR unknown sku');
      return;
    }
    const q = parseInt(qStr, 10);
    const available = stock[sku] - reservations[sku];
    if (q > available) {
      console.log('ERR insufficient');
      return;
    }

    // Commit reservation
    reservations[sku] += q;
    orders[orderId] = { sku, qty: q, status: 'reserved' };
    orderHistory.add(orderId);
    console.log('OK');
  } 
  else if (cmd === 'SHIP') {
    if (tokens.length !== 2) {
      console.log('ERR bad command');
      return;
    }
    const orderId = tokens[1];
    if (!orderHistory.has(orderId)) {
      console.log('ERR unknown order');
      return;
    }
    const order = orders[orderId];
    if (!order || order.status !== 'reserved') {
      console.log('ERR not reserved');
      return;
    }

    // Remove from stock and reservation
    stock[order.sku] -= order.qty;
    reservations[order.sku] -= order.qty;
    order.status = 'shipped';
    console.log('OK');
  } 
  else if (cmd === 'CANCEL') {
    if (tokens.length !== 2) {
      console.log('ERR bad command');
      return;
    }
    const orderId = tokens[1];
    if (!orderHistory.has(orderId)) {
      console.log('ERR unknown order');
      return;
    }
    const order = orders[orderId];
    if (!order || order.status !== 'reserved') {
      console.log('ERR not reserved');
      return;
    }

    // Release reservation back to available stock
    reservations[order.sku] -= order.qty;
    order.status = 'cancelled';
    console.log('OK');
  } 
  else if (cmd === 'STOCK') {
    if (tokens.length !== 2) {
      console.log('ERR bad command');
      return;
    }
    const sku = tokens[1];
    if (!(sku in stock)) {
      console.log('ERR unknown sku');
      return;
    }
    const a = stock[sku] - reservations[sku];
    const r = reservations[sku];
    console.log(`${a} ${r}`);
  } 
  else {
    console.log('ERR bad command');
  }
});

const readline = require('readline');
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

const stock = new Map(); // sku -> total quantity
const reservations = new Map(); // order -> { sku, quantity }
const orderStatus = new Map(); // order -> status (reserved, shipped, cancelled)

rl.on('line', (line) => {
  if (line.trim() === '') return;

  const tokens = line.split(/\s+/);
  const command = tokens[0];

  try {
    if (command === 'ADD') {
      if (tokens.length !== 3) {
        console.log('ERR bad command');
        return;
      }
      const sku = tokens[1];
      const qtyStr = tokens[2];

      // Validate Q
      if (!/^[1-9]\d*$/.test(qtyStr)) {
        console.log('ERR qty');
        return;
      }
      const qty = parseInt(qtyStr, 10);

      // Update stock
      stock.set(sku, (stock.get(sku) || 0) + qty);
      console.log('OK');
    } else if (command === 'RESERVE') {
      if (tokens.length !== 4) {
        console.log('ERR bad command');
        return;
      }
      const order = tokens[1];
      const sku = tokens[2];
      const qtyStr = tokens[3];

      // Validate Q
      if (!/^[1-9]\d*$/.test(qtyStr)) {
        console.log('ERR qty');
        return;
      }
      const qty = parseInt(qtyStr, 10);

      // Check order exists
      if (orderStatus.has(order)) {
        console.log('ERR order exists');
        return;
      }

      // Check sku exists
      if (!stock.has(sku)) {
        console.log('ERR unknown sku');
        return;
      }

      // Check sufficient stock
      const available = stock.get(sku) - (reservations.get(sku) || 0);
      if (qty > available) {
        console.log('ERR insufficient');
        return;
      }

      // Reserve
      reservations.set(sku, (reservations.get(sku) || 0) + qty);
      orderStatus.set(order, { sku, qty });
      console.log('OK');
    } else if (command === 'SHIP') {
      if (tokens.length !== 2) {
        console.log('ERR bad command');
        return;
      }
      const order = tokens[1];

      // Check order exists
      if (!orderStatus.has(order)) {
        console.log('ERR unknown order');
        return;
      }

      // Check order is reserved
      const status = orderStatus.get(order);
      if (status.status !== 'reserved') {
        console.log('ERR not reserved');
        return;
      }

      // Ship: remove from stock and reservations
      const sku = status.sku;
      const qty = status.qty;

      stock.set(sku, stock.get(sku) - qty);
      reservations.set(sku, (reservations.get(sku) || 0) - qty);
      orderStatus.set(order, { ...status, status: 'shipped' });
      console.log('OK');
    } else if (command === 'CANCEL') {
      if (tokens.length !== 2) {
        console.log('ERR bad command');
        return;
      }
      const order = tokens[1];

      // Check order exists
      if (!orderStatus.has(order)) {
        console.log('ERR unknown order');
        return;
      }

      // Check order is reserved
      const status = orderStatus.get(order);
      if (status.status !== 'reserved') {
        console.log('ERR not reserved');
        return;
      }

      // Cancel: return to stock
      const sku = status.sku;
      const qty = status.qty;

      stock.set(sku, stock.get(sku) + qty);
      reservations.set(sku, (reservations.get(sku) || 0) - qty);
      orderStatus.set(order, { ...status, status: 'cancelled' });
      console.log('OK');
    } else if (command === 'STOCK') {
      if (tokens.length !== 2) {
        console.log('ERR bad command');
        return;
      }
      const sku = tokens[1];

      // Check sku exists
      if (!stock.has(sku)) {
        console.log('ERR unknown sku');
        return;
      }

      const total = stock.get(sku);
      const reserved = reservations.get(sku) || 0;
      const available = total - reserved;

      console.log(`${available} ${reserved}`);
    } else {
      console.log('ERR bad command');
    }
  } catch (e) {
    console.log('ERR bad command');
  }
});

rl.on('close', () => {
  process.exit(0);
});

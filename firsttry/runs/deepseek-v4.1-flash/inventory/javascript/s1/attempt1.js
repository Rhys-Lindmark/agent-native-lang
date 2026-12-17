const fs = require('fs');

function isValidQty(s) {
  return /^[1-9][0-9]*$/.test(s);
}

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split('\n');
  const out = [];

  const stock = new Map();      // sku -> total units added
  const reserved = new Map();   // sku -> units held by reserved orders
  const orders = new Map();     // order id -> { sku, qty, status } status: 'reserved' | 'shipped' | 'cancelled'

  function available(sku) {
    return (stock.get(sku) || 0) - (reserved.get(sku) || 0);
  }

  for (let raw of lines) {
    const line = raw.trim();
    if (line === '') continue;
    const tokens = line.split(/\s+/);
    const cmd = tokens[0];

    if (cmd === 'ADD') {
      if (tokens.length !== 3) { out.push('ERR bad command'); continue; }
      const sku = tokens[1];
      const q = tokens[2];
      if (!isValidQty(q)) { out.push('ERR qty'); continue; }
      stock.set(sku, (stock.get(sku) || 0) + Number(q));
      if (!reserved.has(sku)) reserved.set(sku, 0);
      out.push('OK');
    } else if (cmd === 'RESERVE') {
      if (tokens.length !== 4) { out.push('ERR bad command'); continue; }
      const order = tokens[1];
      const sku = tokens[2];
      const q = tokens[3];
      if (orders.has(order)) { out.push('ERR order exists'); continue; }
      if (!isValidQty(q)) { out.push('ERR qty'); continue; }
      if (!stock.has(sku)) { out.push('ERR unknown sku'); continue; }
      const qn = Number(q);
      if (qn > available(sku)) { out.push('ERR insufficient'); continue; }
      reserved.set(sku, (reserved.get(sku) || 0) + qn);
      orders.set(order, { sku, qty: qn, status: 'reserved' });
      out.push('OK');
    } else if (cmd === 'SHIP') {
      if (tokens.length !== 2) { out.push('ERR bad command'); continue; }
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) { out.push('ERR unknown order'); continue; }
      if (o.status !== 'reserved') { out.push('ERR not reserved'); continue; }
      stock.set(o.sku, stock.get(o.sku) - o.qty);
      reserved.set(o.sku, reserved.get(o.sku) - o.qty);
      o.status = 'shipped';
      out.push('OK');
    } else if (cmd === 'CANCEL') {
      if (tokens.length !== 2) { out.push('ERR bad command'); continue; }
      const order = tokens[1];
      const o = orders.get(order);
      if (!o) { out.push('ERR unknown order'); continue; }
      if (o.status !== 'reserved') { out.push('ERR not reserved'); continue; }
      reserved.set(o.sku, reserved.get(o.sku) - o.qty);
      o.status = 'cancelled';
      out.push('OK');
    } else if (cmd === 'STOCK') {
      if (tokens.length !== 2) { out.push('ERR bad command'); continue; }
      const sku = tokens[1];
      if (!stock.has(sku)) { out.push('ERR unknown sku'); continue; }
      out.push(`${available(sku)} ${reserved.get(sku) || 0}`);
    } else {
      out.push('ERR bad command');
    }
  }

  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

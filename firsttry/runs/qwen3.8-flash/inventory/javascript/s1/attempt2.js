const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

// Data structures
const stock = new Map(); // sku -> total units added (current physical stock)
const reserved = new Map(); // order -> { sku, qty }
const usedOrders = new Set(); // all order ids that have been used (reserved, shipped, or cancelled)

function isValidPositiveInteger(s) {
  // Must be a positive integer without leading zero or sign
  if (!/^[1-9][0-9]*$/.test(s)) {
    return false;
  }
  return true;
}

function parseLine(line) {
  const trimmed = line.trim();
  if (trimmed === '') {
    return null; // skip blank lines
  }
  const tokens = trimmed.split(/\s+/);
  return tokens;
}

function handleAdd(tokens) {
  // ADD sku Q
  if (tokens.length !== 3) {
    console.log('ERR bad command');
    return;
  }
  const [, sku, qStr] = tokens;
  
  if (!isValidPositiveInteger(qStr)) {
    console.log('ERR qty');
    return;
  }
  
  const q = parseInt(qStr, 10);
  
  if (!stock.has(sku)) {
    stock.set(sku, 0);
  }
  stock.set(sku, stock.get(sku) + q);
  console.log('OK');
}

function getReservedForSku(sku) {
  let total = 0;
  for (const [orderId, info] of reserved.entries()) {
    if (info.sku === sku) {
      total += info.qty;
    }
  }
  return total;
}

function handleReserve(tokens) {
  // RESERVE order sku Q
  if (tokens.length !== 4) {
    console.log('ERR bad command');
    return;
  }
  const [, orderId, sku, qStr] = tokens;
  
  // Check if order exists already
  if (usedOrders.has(orderId)) {
    console.log('ERR order exists');
    return;
  }
  
  // Check qty validity
  if (!isValidPositiveInteger(qStr)) {
    console.log('ERR qty');
    return;
  }
  
  const q = parseInt(qStr, 10);
  
  // Check if sku is known
  if (!stock.has(sku)) {
    console.log('ERR unknown sku');
    return;
  }
  
  // Check availability
  const totalStock = stock.get(sku);
  const reservedQty = getReservedForSku(sku);
  const available = totalStock - reservedQty;
  
  if (q > available) {
    console.log('ERR insufficient');
    return;
  }
  
  // All good, reserve it
  reserved.set(orderId, { sku, qty: q });
  usedOrders.add(orderId);
  console.log('OK');
}

function handleShip(tokens) {
  // SHIP order
  if (tokens.length !== 2) {
    console.log('ERR bad command');
    return;
  }
  const [, orderId] = tokens;
  
  // Check if order exists and is currently reserved
  if (!usedOrders.has(orderId)) {
    console.log('ERR unknown order');
    return;
  }
  
  if (!reserved.has(orderId)) {
    console.log('ERR not reserved');
    return;
  }
  
  // Ship the order: remove from reserved AND subtract from stock
  const info = reserved.get(orderId);
  reserved.delete(orderId);
  
  // Units leave stock
  if (stock.has(info.sku)) {
    stock.set(info.sku, stock.get(info.sku) - info.qty);
  }
  
  console.log('OK');
}

function handleCancel(tokens) {
  // CANCEL order
  if (tokens.length !== 2) {
    console.log('ERR bad command');
    return;
  }
  const [, orderId] = tokens;
  
  // Check if order exists and is currently reserved
  if (!usedOrders.has(orderId)) {
    console.log('ERR unknown order');
    return;
  }
  
  if (!reserved.has(orderId)) {
    console.log('ERR not reserved');
    return;
  }
  
  // Cancel the order: remove from reserved (units become available again, but stock remains unchanged)
  reserved.delete(orderId);
  console.log('OK');
}

function handleStock(tokens) {
  // STOCK sku
  if (tokens.length !== 2) {
    console.log('ERR bad command');
    return;
  }
  const [, sku] = tokens;
  
  // Check if sku is known
  if (!stock.has(sku)) {
    console.log('ERR unknown sku');
    return;
  }
  
  const totalStock = stock.get(sku);
  const reservedQty = getReservedForSku(sku);
  const available = totalStock - reservedQty;
  
  console.log(`${available} ${reservedQty}`);
}

rl.on('line', (line) => {
  const tokens = parseLine(line);
  if (tokens === null) {
    return; // skip blank lines
  }
  
  const command = tokens[0];
  
  switch (command) {
    case 'ADD':
      handleAdd(tokens);
      break;
    case 'RESERVE':
      handleReserve(tokens);
      break;
    case 'SHIP':
      handleShip(tokens);
      break;
    case 'CANCEL':
      handleCancel(tokens);
      break;
    case 'STOCK':
      handleStock(tokens);
      break;
    default:
      console.log('ERR bad command');
      break;
  }
});

rl.on('close', () => {
  process.exit(0);
});

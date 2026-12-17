const fs = require('fs');

function main() {
  const input = fs.readFileSync('/dev/stdin', 'utf8');
  const lines = input.split('\n');
  
  // Data structures
  // stock: Map<sku, totalUnits> - total units added via ADD (physical inventory)
  // reservedOrders: Map<orderId, { sku, qty }> - orders that are currently reserved
  // orderStatus: Map<orderId, 'reserved' | 'shipped' | 'cancelled'> - to track if an order id has been used
  
  const stock = new Map();
  const reservedOrders = new Map();
  const orderStatus = new Map();
  
  const outputLines = [];
  
  for (const line of lines) {
    const trimmed = line.trim();
    if (trimmed === '') continue;
    
    const tokens = trimmed.split(/\s+/);
    let result = '';
    
    const cmd = tokens[0];
    
    if (cmd === 'ADD') {
      // ADD sku Q
      if (tokens.length !== 3) {
        result = 'ERR bad command';
      } else {
        const sku = tokens[1];
        const qStr = tokens[2];
        
        if (!isValidPositiveInteger(qStr)) {
          result = 'ERR qty';
        } else {
          const q = parseInt(qStr, 10);
          const current = stock.get(sku) || 0;
          stock.set(sku, current + q);
          result = 'OK';
        }
      }
    } else if (cmd === 'RESERVE') {
      // RESERVE order sku Q
      if (tokens.length !== 4) {
        result = 'ERR bad command';
      } else {
        const orderId = tokens[1];
        const sku = tokens[2];
        const qStr = tokens[3];
        
        // Check order exists first
        if (orderStatus.has(orderId)) {
          result = 'ERR order exists';
        } else if (!isValidPositiveInteger(qStr)) {
          result = 'ERR qty';
        } else if (!stock.has(sku)) {
          result = 'ERR unknown sku';
        } else {
          const q = parseInt(qStr, 10);
          // Calculate available: stock minus units held by reserved orders
          const totalStock = stock.get(sku);
          let reservedForSku = 0;
          for (const [oid, info] of reservedOrders.entries()) {
            if (info.sku === sku) {
              reservedForSku += info.qty;
            }
          }
          const available = totalStock - reservedForSku;
          
          if (q > available) {
            result = 'ERR insufficient';
          } else {
            reservedOrders.set(orderId, { sku, qty: q });
            orderStatus.set(orderId, 'reserved');
            result = 'OK';
          }
        }
      }
    } else if (cmd === 'SHIP') {
      // SHIP order
      if (tokens.length !== 2) {
        result = 'ERR bad command';
      } else {
        const orderId = tokens[1];
        
        if (!orderStatus.has(orderId)) {
          result = 'ERR unknown order';
        } else if (orderStatus.get(orderId) !== 'reserved') {
          result = 'ERR not reserved';
        } else {
          const info = reservedOrders.get(orderId);
          // Remove from reserved orders
          reservedOrders.delete(orderId);
          // Ship it: reduce physical stock
          const currentStock = stock.get(info.sku);
          stock.set(info.sku, currentStock - info.qty);
          orderStatus.set(orderId, 'shipped');
          result = 'OK';
        }
      }
    } else if (cmd === 'CANCEL') {
      // CANCEL order
      if (tokens.length !== 2) {
        result = 'ERR bad command';
      } else {
        const orderId = tokens[1];
        
        if (!orderStatus.has(orderId)) {
          result = 'ERR unknown order';
        } else if (orderStatus.get(orderId) !== 'reserved') {
          result = 'ERR not reserved';
        } else {
          // Remove from reserved orders (units become available again)
          reservedOrders.delete(orderId);
          orderStatus.set(orderId, 'cancelled');
          result = 'OK';
        }
      }
    } else if (cmd === 'STOCK') {
      // STOCK sku
      if (tokens.length !== 2) {
        result = 'ERR bad command';
      } else {
        const sku = tokens[1];
        
        if (!stock.has(sku)) {
          result = 'ERR unknown sku';
        } else {
          const totalStock = stock.get(sku);
          let reservedForSku = 0;
          for (const [oid, info] of reservedOrders.entries()) {
            if (info.sku === sku) {
              reservedForSku += info.qty;
            }
          }
          const available = totalStock - reservedForSku;
          result = `${available} ${reservedForSku}`;
        }
      }
    } else {
      // Unknown command
      result = 'ERR bad command';
    }
    
    outputLines.push(result);
  }
  
  process.stdout.write(outputLines.join('\n') + '\n');
}

function isValidPositiveInteger(str) {
  // Must be a positive integer without leading zero or sign
  // Valid: "5", "10", "100"
  // Invalid: "0", "-1", "+5", "05", "007", "abc", "", "1.5"
  
  if (str.length === 0) return false;
  
  // Check if all characters are digits
  for (let i = 0; i < str.length; i++) {
    if (str[i] < '0' || str[i] > '9') return false;
  }
  
  // No leading zero unless it's just "0" (but "0" is invalid since must be positive)
  if (str.length > 1 && str[0] === '0') return false;
  
  // Must be positive, so not "0"
  if (str === '0') return false;
  
  return true;
}

main();

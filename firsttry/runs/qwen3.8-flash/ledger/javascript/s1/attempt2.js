const fs = require('fs');

function main() {
  const input = fs.readFileSync('/dev/stdin', 'utf8');
  const lines = input.split(/\r?\n/);
  
  // Map to store account balances: name -> balance (integer)
  const accounts = new Map();
  
  const outputLines = [];
  
  for (const line of lines) {
    const trimmed = line.trim();
    if (trimmed === '') continue;
    
    const tokens = trimmed.split(/\s+/);
    const cmd = tokens[0];
    
    let result = null;
    
    switch (cmd) {
      case 'OPEN': {
        const name = tokens[1];
        if (!name) break; // Malformed, skip
        
        if (accounts.has(name)) {
          result = 'ERR exists';
        } else {
          accounts.set(name, 0);
          result = 'OK';
        }
        break;
      }
      
      case 'DEPOSIT': {
        const name = tokens[1];
        const amtStr = tokens[2];
        
        if (!name || !amtStr) break; // Malformed
        
        if (!accounts.has(name)) {
          result = 'ERR unknown';
          break;
        }
        
        const amt = parseInt(amtStr, 10);
        if (isNaN(amt) || amt <= 0) {
          result = 'ERR amount';
          break;
        }
        
        accounts.set(name, accounts.get(name) + amt);
        result = 'OK';
        break;
      }
      
      case 'WITHDRAW': {
        const name = tokens[1];
        const amtStr = tokens[2];
        
        if (!name || !amtStr) break; // Malformed
        
        if (!accounts.has(name)) {
          result = 'ERR unknown';
          break;
        }
        
        const amt = parseInt(amtStr, 10);
        if (isNaN(amt) || amt <= 0) {
          result = 'ERR amount';
          break;
        }
        
        const balance = accounts.get(name);
        if (balance < amt) {
          result = 'ERR insufficient';
          break;
        }
        
        accounts.set(name, balance - amt);
        result = 'OK';
        break;
      }
      
      case 'TRANSFER': {
        const from = tokens[1];
        const to = tokens[2];
        const amtStr = tokens[3];
        
        if (!from || !to || !amtStr) break; // Malformed
        
        // Check existence first
        if (!accounts.has(from) || !accounts.has(to)) {
          result = 'ERR unknown';
          break;
        }
        
        // Check self transfer
        if (from === to) {
          result = 'ERR self';
          break;
        }
        
        // Check amount
        const amt = parseInt(amtStr, 10);
        if (isNaN(amt) || amt <= 0) {
          result = 'ERR amount';
          break;
        }
        
        // Check sufficient funds
        const fromBalance = accounts.get(from);
        if (fromBalance < amt) {
          result = 'ERR insufficient';
          break;
        }
        
        // Apply transfer
        accounts.set(from, fromBalance - amt);
        accounts.set(to, accounts.get(to) + amt);
        result = 'OK';
        break;
      }
      
      case 'BALANCE': {
        const name = tokens[1];
        if (!name) break; // Malformed
        
        if (!accounts.has(name)) {
          result = 'ERR unknown';
          break;
        }
        
        result = String(accounts.get(name));
        break;
      }
      
      default:
        // Unknown command, ignore
        break;
    }
    
    if (result !== null) {
      outputLines.push(result);
    }
  }
  
  // Calculate total balance
  let total = 0;
  for (const balance of accounts.values()) {
    total += balance;
  }
  
  outputLines.push(`TOTAL ${total}`);
  
  console.log(outputLines.join('\n'));
}

main();

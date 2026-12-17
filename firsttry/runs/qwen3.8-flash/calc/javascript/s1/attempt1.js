const fs = require('fs');

function parseExpression(input) {
  let pos = 0;
  
  function skipWhitespace() {
    while (pos < input.length && /\s/.test(input[pos])) {
      pos++;
    }
  }
  
  function peek() {
    skipWhitespace();
    if (pos >= input.length) return null;
    return input[pos];
  }
  
  function consume(ch) {
    skipWhitespace();
    if (pos < input.length && input[pos] === ch) {
      pos++;
      return true;
    }
    return false;
  }
  
  function parseAtom() {
    skipWhitespace();
    if (consume('(')) {
      const result = parseExpr();
      if (!consume(')')) {
        throw new Error('parse');
      }
      return result;
    }
    
    // Parse non-negative decimal integer
    skipWhitespace();
    let numStr = '';
    while (pos < input.length && /\d/.test(input[pos])) {
      numStr += input[pos];
      pos++;
    }
    
    if (numStr === '') {
      throw new Error('parse');
    }
    
    return BigInt(numStr);
  }
  
  function parseUnary() {
    skipWhitespace();
    if (consume('-')) {
      const operand = parseUnary();
      return -operand;
    }
    return parseAtom();
  }
  
  function parseTerm() {
    let left = parseUnary();
    
    while (true) {
      skipWhitespace();
      const op = peek();
      if (op === '*' || op === '/' || op === '%') {
        pos++;
        const right = parseUnary();
        
        if (op === '*') {
          left = left * right;
        } else if (op === '/') {
          if (right === 0n) {
            throw new Error('div0');
          }
          // Integer division truncating toward zero
          // For BigInt, / truncates toward negative infinity for negative results
          // We need to truncate toward zero
          const quotient = left / right;
          // Check if we need to adjust: BigInt / truncates toward -inf
          // e.g., -7/2 in BigInt gives -4, but we want -3
          // The condition: if the remainder is non-zero and signs differ, add 1
          const remainder = left % right;
          if (remainder !== 0n && ((left < 0n) !== (right < 0n))) {
            left = quotient + 1n;
          } else {
            left = quotient;
          }
        } else if (op === '%') {
          if (right === 0n) {
            throw new Error('div0');
          }
          // Remainder with sign of left operand
          // BigInt % already gives remainder with sign of dividend (left operand)
          left = left % right;
        }
      } else {
        break;
      }
    }
    
    return left;
  }
  
  function parseExpr() {
    let left = parseTerm();
    
    while (true) {
      skipWhitespace();
      const op = peek();
      if (op === '+' || op === '-') {
        pos++;
        const right = parseTerm();
        
        if (op === '+') {
          left = left + right;
        } else {
          left = left - right;
        }
      } else {
        break;
      }
    }
    
    return left;
  }
  
  const result = parseExpr();
  skipWhitespace();
  
  // Ensure entire input was consumed
  if (pos !== input.length) {
    throw new Error('parse');
  }
  
  return result;
}

function main() {
  const input = fs.readFileSync(0, 'utf8');
  const lines = input.split(/\r?\n/);
  
  const outputs = [];
  
  for (const line of lines) {
    // Ignore blank lines
    if (line.trim() === '') {
      continue;
    }
    
    try {
      const result = parseExpression(line);
      outputs.push(result.toString());
    } catch (e) {
      if (e.message === 'parse') {
        outputs.push('ERR parse');
      } else if (e.message === 'div0') {
        outputs.push('ERR div0');
      } else {
        outputs.push('ERR parse');
      }
    }
  }
  
  process.stdout.write(outputs.join('\n') + '\n');
}

main();

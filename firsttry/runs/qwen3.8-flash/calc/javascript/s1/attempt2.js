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
          // In JavaScript, Math.trunc(a/b) works for numbers, but we use BigInt.
          // For BigInt, / truncates towards negative infinity.
          // We want truncation towards zero.
          // Example: -7 / 2. BigInt gives -4. We want -3.
          // Formula: If signs differ and remainder != 0, add 1 to quotient.
          
          const quotient = left / right;
          const remainder = left % right;
          
          // Check if truncation is needed
          // Signs differ: one positive, one negative
          const signsDiffer = (left < 0n) !== (right < 0n);
          
          if (signsDiffer && remainder !== 0n) {
            left = quotient + 1n;
          } else {
            left = quotient;
          }
        } else if (op === '%') {
          if (right === 0n) {
            throw new Error('div0');
          }
          // Remainder with sign of left operand
          // BigInt % already satisfies this property in most cases? 
          // Let's verify: (-7) % 3 in JS BigInt is -1. Correct.
          // 7 % (-3) in JS BigInt is 1. Correct.
          // So standard BigInt % works for the required semantics.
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

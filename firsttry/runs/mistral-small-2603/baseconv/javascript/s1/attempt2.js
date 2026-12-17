const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

rl.on('line', (line) => {
  const tokens = line.trim().split(/\s+/);
  if (tokens.length !== 3) {
    console.log('ERR');
    return;
  }

  const [FStr, TStr, D] = tokens;

  // Validate F and T
  const F = parseInt(FStr, 10);
  const T = parseInt(TStr, 10);

  if (isNaN(F) || isNaN(T)) {
    console.log('ERR');
    return;
  }

  if (F < 2 || F > 36 || T < 2 || T > 36) {
    console.log('ERR');
    return;
  }

  // Validate D
  if (D.length === 0) {
    console.log('ERR');
    return;
  }

  const validChars = '0123456789abcdefghijklmnopqrstuvwxyz';
  const lowerD = D.toLowerCase();
  for (const char of lowerD) {
    if (!validChars.includes(char) || validChars.indexOf(char) >= F) {
      console.log('ERR');
      return;
    }
  }

  // Convert D from base F to decimal
  let decimalValue = 0n;
  for (let i = 0; i < lowerD.length; i++) {
    const char = lowerD[i];
    const digit = validChars.indexOf(char);
    decimalValue = decimalValue * BigInt(F) + BigInt(digit);
  }

  // Check for overflow: 2^64 = 18446744073709551616
  const maxValue = 18446744073709551616n;
  if (decimalValue >= maxValue) {
    console.log('OVERFLOW');
    return;
  }

  // Convert decimalValue to base T
  if (decimalValue === 0n) {
    console.log('0');
    return;
  }

  const digits = [];
  let n = decimalValue;
  while (n > 0n) {
    const remainder = n % BigInt(T);
    digits.push(validChars[Number(remainder)]);
    n = n / BigInt(T);
  }

  console.log(digits.reverse().join(''));
});

rl.on('close', () => {
  process.exit(0);
});

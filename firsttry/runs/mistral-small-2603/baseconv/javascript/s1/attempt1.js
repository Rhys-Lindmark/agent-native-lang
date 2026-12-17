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

  if (
    !/^[2-9]\d*$/.test(FStr) || F < 2 || F > 36 ||
    !/^[2-9]\d*$/.test(TStr) || T < 2 || T > 36
  ) {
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

  // Convert D from base F to decimal (BigInt)
  let decimalValue;
  try {
    decimalValue = BigInt('0' + lowerD);
  } catch {
    console.log('ERR');
    return;
  }

  // Check for overflow: 2^64 = 18446744073709551616
  const maxValue = BigInt('18446744073709551616');
  if (decimalValue >= maxValue) {
    console.log('OVERFLOW');
    return;
  }

  // Convert decimalValue to base T
  if (decimalValue === BigInt(0)) {
    console.log('0');
    return;
  }

  const digits = [];
  let n = decimalValue;
  const digitChars = '0123456789abcdefghijklmnopqrstuvwxyz';

  while (n > BigInt(0)) {
    const remainder = Number(n % BigInt(T));
    digits.push(digitChars[remainder]);
    n = n / BigInt(T);
  }

  console.log(digits.reverse().join(''));
});

rl.on('close', () => {
  process.exit(0);
});

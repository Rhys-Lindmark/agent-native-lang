const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

function encode(s) {
  if (s.length === 0) return '';

  let result = '';
  let currentChar = s[0];
  let count = 1;

  for (let i = 1; i < s.length; i++) {
    if (s[i] === currentChar) {
      count++;
    } else {
      result += count + currentChar;
      currentChar = s[i];
      count = 1;
    }
  }

  result += count + currentChar;
  return result;
}

function decode(s) {
  if (s.length === 0) return '';

  let result = '';
  let i = 0;

  while (i < s.length) {
    // Extract number part
    let numStr = '';
    while (i < s.length && /\d/.test(s[i])) {
      numStr += s[i];
      i++;
    }

    // Validate number
    if (numStr.length === 0) return 'ERR';
    if (numStr[0] === '0') return 'ERR';

    const num = parseInt(numStr, 10);
    if (isNaN(num) || num < 1) return 'ERR';

    // Extract character part
    if (i >= s.length) return 'ERR';
    const char = s[i];
    i++;

    // Append the decoded string
    result += char.repeat(num);
  }

  return result;
}

rl.on('line', (line) => {
  if (line.trim() === '') return;

  const parts = line.split(' ');
  if (parts.length < 2) {
    console.log('ERR');
    return;
  }

  const command = parts[0];
  const s = parts.slice(1).join(' ');

  if (command === 'E') {
    console.log(encode(s));
  } else if (command === 'D') {
    console.log(decode(s));
  } else {
    console.log('ERR');
  }
});

rl.on('close', () => {
  process.exit(0);
});

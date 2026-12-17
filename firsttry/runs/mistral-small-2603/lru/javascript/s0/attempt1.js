const readline = require('readline');
const { stdin, stdout } = require('process');

const rl = readline.createInterface({
  input: stdin,
  output: stdout,
  terminal: false
});

let capacity = 0;
const cache = new Map();
const order = [];

function updateOrder(key) {
  const index = order.indexOf(key);
  if (index !== -1) {
    order.splice(index, 1);
  }
  order.unshift(key);
}

function evict() {
  const lruKey = order.pop();
  if (lruKey !== undefined) {
    cache.delete(lruKey);
  }
}

rl.on('line', (line) => {
  if (capacity === 0) {
    return;
  }

  const [command, ...parts] = line.split(' ');
  const key = parts[0];

  if (command === 'PUT') {
    const value = parts[1];
    cache.set(key, value);
    updateOrder(key);

    if (cache.size > capacity) {
      evict();
    }
  } else if (command === 'GET') {
    if (cache.has(key)) {
      const value = cache.get(key);
      updateOrder(key);
      console.log(value);
    } else {
      console.log(-1);
    }
  } else if (line === '') {
    // Ignore empty lines
  } else {
    console.error('ERR');
    rl.close();
    process.exit(0);
  }
});

rl.on('close', () => {
  process.exit(0);
});

let firstLine = true;
rl.on('line', (line) => {
  if (firstLine) {
    capacity = parseInt(line, 10);
    if (isNaN(capacity) || capacity < 0 || capacity > 100000) {
      console.error('ERR');
      rl.close();
      process.exit(0);
    }
    firstLine = false;
  } else {
    // Handle subsequent lines in the existing handler
  }
});

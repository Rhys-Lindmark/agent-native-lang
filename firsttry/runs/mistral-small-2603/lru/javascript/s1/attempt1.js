const readline = require('readline');
const { stdin, stdout } = require('process');

const rl = readline.createInterface({ input: stdin, output: stdout });

class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.cache = new Map();
    this.accessOrder = [];
  }

  get(k) {
    if (!this.cache.has(k)) {
      return -1;
    }
    // Move to most recently used
    this._moveToFront(k);
    return this.cache.get(k);
  }

  put(k, v) {
    if (this.capacity === 0) return; // nothing stored with C=0

    if (this.cache.has(k)) {
      // Update existing value and move to front
      this.cache.set(k, v);
      this._moveToFront(k);
    } else {
      // Add new entry
      if (this.accessOrder.length >= this.capacity) {
        // Evict least recently used
        const lruKey = this.accessOrder.pop();
        this.cache.delete(lruKey);
      }
      this.cache.set(k, v);
      this.accessOrder.unshift(k); // add to front
    }
  }

  _moveToFront(k) {
    const index = this.accessOrder.indexOf(k);
    if (index > 0) {
      this.accessOrder.splice(index, 1); // remove from current position
      this.accessOrder.unshift(k); // add to front
    }
  }
}

let capacity = 0;
let cache = null;
let processingInput = false;

rl.on('line', (line) => {
  if (!processingInput) {
    // First line is capacity
    capacity = parseInt(line.trim(), 10) || 0;
    cache = new LRUCache(capacity);
    processingInput = true;
    return;
  }

  const parts = line.trim().split(/\s+/);
  if (parts.length === 0) return;

  const command = parts[0];
  if (command === 'GET') {
    if (parts.length < 2) {
      console.log(-1);
      return;
    }
    const k = parts[1];
    const result = cache.get(k);
    console.log(result);
  } else if (command === 'PUT') {
    if (parts.length < 3) return; // ignore malformed PUT
    const k = parts[1];
    const v = parts[2];
    cache.put(k, v);
  }
});

rl.on('close', () => {
  // Explicit exit to ensure status 0
  process.exit(0);
});

// Handle unexpected errors gracefully
process.on('uncaughtException', (err) => {
  console.error('ERR');
  process.exit(0);
});

process.on('unhandledRejection', (err) => {
  console.error('ERR');
  process.exit(0);
});

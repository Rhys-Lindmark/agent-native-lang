const readline = require('readline');
const { createInterface } = readline;

const rl = createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

class PriorityQueue {
  constructor() {
    this.queue = [];
    this.entryMap = new Map(); // name -> {priority, insertionIndex, entry}
    this.insertionCounter = 0;
  }

  add(name, priority) {
    if (this.entryMap.has(name)) {
      return false;
    }
    const entry = { name, priority, insertionIndex: this.insertionCounter++ };
    this.entryMap.set(name, entry);
    this.queue.push(entry);
    this.siftUp(this.queue.length - 1);
    return true;
  }

  run() {
    if (this.queue.length === 0) {
      return null;
    }
    const entry = this.queue[0];
    this._removeEntry(entry);
    return entry.name;
  }

  peek() {
    if (this.queue.length === 0) {
      return null;
    }
    return this.queue[0].name;
  }

  boost(name, delta) {
    const entry = this.entryMap.get(name);
    if (!entry) {
      return false;
    }
    entry.priority += delta;
    this.siftUp(this._indexOf(entry));
    return true;
  }

  count() {
    return this.queue.length;
  }

  _removeEntry(entry) {
    const index = this._indexOf(entry);
    if (index === -1) return false;

    const last = this.queue.pop();
    if (index < this.queue.length) {
      this.queue[index] = last;
      this.siftDown(index);
      this.siftUp(index);
    }
    this.entryMap.delete(entry.name);
    return true;
  }

  _indexOf(entry) {
    for (let i = 0; i < this.queue.length; i++) {
      if (this.queue[i] === entry) {
        return i;
      }
    }
    return -1;
  }

  siftUp(index) {
    let entry = this.queue[index];
    while (index > 0) {
      const parentIndex = (index - 1) >> 1;
      const parent = this.queue[parentIndex];
      if (this._compare(entry, parent) >= 0) break;
      this.queue[index] = parent;
      this.queue[parentIndex] = entry;
      index = parentIndex;
    }
  }

  siftDown(index) {
    const lastIndex = this.queue.length - 1;
    while (true) {
      const leftChildIndex = (index << 1) + 1;
      if (leftChildIndex > lastIndex) break;
      const rightChildIndex = leftChildIndex + 1;
      let smallest = leftChildIndex;
      if (rightChildIndex <= lastIndex && this._compare(this.queue[rightChildIndex], this.queue[leftChildIndex]) < 0) {
        smallest = rightChildIndex;
      }
      if (this._compare(this.queue[index], this.queue[smallest]) <= 0) break;
      [this.queue[index], this.queue[smallest]] = [this.queue[smallest], this.queue[index]];
      index = smallest;
    }
  }

  _compare(a, b) {
    if (a.priority !== b.priority) {
      return b.priority - a.priority; // Higher priority comes first
    }
    return a.insertionIndex - b.insertionIndex; // Earlier insertion comes first
  }
}

const pq = new PriorityQueue();
let outputLines = [];

rl.on('line', (line) => {
  if (line.trim() === '') return;

  const parts = line.split(' ');
  const command = parts[0];

  try {
    switch (command) {
      case 'ADD': {
        const name = parts[1];
        const priority = parseInt(parts[2], 10);
        const success = pq.add(name, priority);
        outputLines.push(success ? 'OK' : 'ERR');
        break;
      }
      case 'RUN': {
        const name = pq.run();
        outputLines.push(name !== null ? name : 'IDLE');
        break;
      }
      case 'PEEK': {
        const name = pq.peek();
        outputLines.push(name !== null ? name : 'IDLE');
        break;
      }
      case 'BOOST': {
        const name = parts[1];
        const delta = parseInt(parts[2], 10);
        const success = pq.boost(name, delta);
        outputLines.push(success ? 'OK' : 'ERR');
        break;
      }
      case 'COUNT': {
        outputLines.push(pq.count().toString());
        break;
      }
    }
  } catch (e) {
    outputLines.push('ERR');
  }
});

rl.on('close', () => {
  console.log(outputLines.join('\n'));
  process.exit(0);
});

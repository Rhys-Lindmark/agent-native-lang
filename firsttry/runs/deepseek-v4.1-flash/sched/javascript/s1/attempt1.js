const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

// Min-heap implementation for max priority, then min seq
class Heap {
  constructor() {
    this.data = [];
  }
  // compare returns true if a should be higher in heap than b (i.e., a is "less" in min-heap sense)
  less(a, b) {
    if (a.priority !== b.priority) return a.priority > b.priority;
    return a.seq < b.seq;
  }
  push(item) {
    this.data.push(item);
    this._siftUp(this.data.length - 1);
  }
  pop() {
    if (this.data.length === 0) return null;
    const top = this.data[0];
    const last = this.data.pop();
    if (this.data.length > 0) {
      this.data[0] = last;
      this._siftDown(0);
    }
    return top;
  }
  peek() {
    return this.data.length > 0 ? this.data[0] : null;
  }
  size() {
    return this.data.length;
  }
  _siftUp(i) {
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (this.less(this.data[i], this.data[parent])) {
        [this.data[i], this.data[parent]] = [this.data[parent], this.data[i]];
        i = parent;
      } else break;
    }
  }
  _siftDown(i) {
    const n = this.data.length;
    while (true) {
      let smallest = i;
      const left = 2 * i + 1;
      const right = 2 * i + 2;
      if (left < n && this.less(this.data[left], this.data[smallest])) smallest = left;
      if (right < n && this.less(this.data[right], this.data[smallest])) smallest = right;
      if (smallest !== i) {
        [this.data[i], this.data[smallest]] = [this.data[smallest], this.data[i]];
        i = smallest;
      } else break;
    }
  }
}

const tasks = new Map(); // name -> {priority, seq, version}
const heap = new Heap();
let seqCounter = 0;
let count = 0;

function cleanHeap() {
  while (heap.size() > 0) {
    const top = heap.peek();
    const task = tasks.get(top.name);
    if (!task || task.version !== top.version) {
      heap.pop();
    } else {
      break;
    }
  }
}

rl.on('line', (line) => {
  line = line.trim();
  if (line === '') return;
  const parts = line.split(' ');
  const cmd = parts[0];

  if (cmd === 'ADD') {
    const name = parts[1];
    const p = Number(parts[2]);
    if (tasks.has(name)) {
      console.log('ERR');
    } else {
      const seq = seqCounter++;
      tasks.set(name, { priority: p, seq, version: 0 });
      heap.push({ priority: p, seq, name, version: 0 });
      count++;
      console.log('OK');
    }
  } else if (cmd === 'RUN') {
    cleanHeap();
    if (heap.size() === 0) {
      console.log('IDLE');
    } else {
      const top = heap.pop();
      tasks.delete(top.name);
      count--;
      console.log(top.name);
    }
  } else if (cmd === 'PEEK') {
    cleanHeap();
    if (heap.size() === 0) {
      console.log('IDLE');
    } else {
      console.log(heap.peek().name);
    }
  } else if (cmd === 'BOOST') {
    const name = parts[1];
    const d = Number(parts[2]);
    const task = tasks.get(name);
    if (!task) {
      console.log('ERR');
    } else {
      task.priority += d;
      task.seq = seqCounter++;
      task.version++;
      heap.push({ priority: task.priority, seq: task.seq, name, version: task.version });
      console.log('OK');
    }
  } else if (cmd === 'COUNT') {
    console.log(count);
  }
});

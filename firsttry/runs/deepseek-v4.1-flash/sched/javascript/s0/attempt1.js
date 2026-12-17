'use strict';

const fs = require('fs');

// We need a priority queue that supports:
//  - insert with (priority, sequence)
//  - extract max by (priority, sequence) where larger priority wins,
//    and among equal priorities, smaller sequence (earlier eligible) wins.
//  - increase priority of an existing element (BOOST) and update its sequence to "now".
//
// We'll implement a binary heap with an index map for O(log n) updates.

class MaxHeap {
  constructor() {
    this.heap = []; // array of {name, prio, seq}
    this.pos = new Map(); // name -> index in heap
  }

  size() {
    return this.heap.length;
  }

  // Compare: a is "better" (should come out first) than b?
  // Better = higher prio; tie -> smaller seq.
  better(a, b) {
    if (a.prio !== b.prio) return a.prio > b.prio;
    return a.seq < b.seq;
  }

  swap(i, j) {
    const hi = this.heap[i], hj = this.heap[j];
    this.heap[i] = hj;
    this.heap[j] = hi;
    this.pos.set(hj.name, i);
    this.pos.set(hi.name, j);
  }

  siftUp(i) {
    const h = this.heap;
    while (i > 0) {
      const parent = (i - 1) >> 1;
      if (this.better(h[i], h[parent])) {
        this.swap(i, parent);
        i = parent;
      } else break;
    }
  }

  siftDown(i) {
    const h = this.heap;
    const n = h.length;
    while (true) {
      let best = i;
      const l = 2 * i + 1, r = 2 * i + 2;
      if (l < n && this.better(h[l], h[best])) best = l;
      if (r < n && this.better(h[r], h[best])) best = r;
      if (best !== i) {
        this.swap(i, best);
        i = best;
      } else break;
    }
  }

  push(item) {
    this.heap.push(item);
    const idx = this.heap.length - 1;
    this.pos.set(item.name, idx);
    this.siftUp(idx);
  }

  peek() {
    return this.heap.length ? this.heap[0] : null;
  }

  pop() {
    if (this.heap.length === 0) return null;
    const top = this.heap[0];
    const last = this.heap.pop();
    this.pos.delete(top.name);
    if (this.heap.length > 0) {
      this.heap[0] = last;
      this.pos.set(last.name, 0);
      this.siftDown(0);
    }
    return top;
  }

  // Update priority and seq for existing name; re-heapify.
  update(name, newPrio, newSeq) {
    const idx = this.pos.get(name);
    if (idx === undefined) return false;
    const item = this.heap[idx];
    item.prio = newPrio;
    item.seq = newSeq;
    // Priority increased (d can be negative though). Handle both directions.
    this.siftUp(idx);
    // After siftUp, the item might have moved; find its new position.
    const newIdx = this.pos.get(name);
    this.siftDown(newIdx);
    return true;
  }
}

function main() {
  const data = fs.readFileSync(0, 'utf8');
  const lines = data.split('\n');

  const heap = new MaxHeap();
  let seqCounter = 0;

  const out = [];

  for (let i = 0; i < lines.length; i++) {
    let line = lines[i];
    // Strip trailing \r just in case
    if (line.endsWith('\r')) line = line.slice(0, -1);
    if (line.length === 0) continue;

    // Tokenize by single spaces (well-formed input)
    const parts = line.split(' ');
    const cmd = parts[0];

    if (cmd === 'ADD') {
      const name = parts[1];
      const p = Number(parts[2]);
      if (heap.pos.has(name)) {
        out.push('ERR');
      } else {
        heap.push({ name, prio: p, seq: seqCounter++ });
        out.push('OK');
      }
    } else if (cmd === 'RUN') {
      const top = heap.pop();
      if (top === null) out.push('IDLE');
      else out.push(top.name);
    } else if (cmd === 'PEEK') {
      const top = heap.peek();
      if (top === null) out.push('IDLE');
      else out.push(top.name);
    } else if (cmd === 'BOOST') {
      const name = parts[1];
      const d = Number(parts[2]);
      if (!heap.pos.has(name)) {
        out.push('ERR');
      } else {
        const idx = heap.pos.get(name);
        const item = heap.heap[idx];
        const newPrio = item.prio + d;
        heap.update(name, newPrio, seqCounter++);
        out.push('OK');
      }
    } else if (cmd === 'COUNT') {
      out.push(String(heap.size()));
    }
  }

  process.stdout.write(out.join('\n') + (out.length ? '\n' : ''));
}

main();

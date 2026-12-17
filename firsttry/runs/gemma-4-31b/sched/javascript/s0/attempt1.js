"use strict";

const fs = require('fs');

/**
 * Priority Queue implementation using a Max-Heap.
 * Since priorities can be very large and we need to handle tie-breaking 
 * by insertion/update order, we store a sequence number.
 */
class PriorityScheduler {
    constructor() {
        this.heap = [];
        this.nameMap = new Map(); // Maps name -> index in heap
        this.sequence = 0; // Global counter to track eligibility order
    }

    // Compare two elements: return true if a is "better" than b
    isBetter(a, b) {
        if (a.priority !== b.priority) {
            return a.priority > b.priority;
        }
        // Higher sequence number means it became eligible later.
        // The task that became eligible EARLIEST wins (lower sequence number).
        return a.seq < b.seq;
    }

    swap(i, j) {
        const temp = this.heap[i];
        this.heap[i] = this.heap[j];
        this.heap[j] = temp;
        this.nameMap.set(this.heap[i].name, i);
        this.nameMap.set(this.heap[j].name, j);
    }

    bubbleUp(idx) {
        while (idx > 0) {
            let parent = Math.floor((idx - 1) / 2);
            if (this.isBetter(this.heap[idx], this.heap[parent])) {
                this.swap(idx, parent);
                idx = parent;
            } else {
                break;
            }
        }
    }

    bubbleDown(idx) {
        while (true) {
            let left = 2 * idx + 1;
            let right = 2 * idx + 2;
            let best = idx;

            if (left < this.heap.length && this.isBetter(this.heap[left], this.heap[best])) {
                best = left;
            }
            if (right < this.heap.length && this.isBetter(this.heap[right], this.heap[best])) {
                best = right;
            }

            if (best !== idx) {
                this.swap(idx, best);
                idx = best;
            } else {
                break;
            }
        }
    }

    add(name, priority) {
        if (this.nameMap.has(name)) return "ERR";
        
        const node = {
            name: name,
            priority: BigInt(priority),
            seq: this.sequence++
        };
        this.heap.push(node);
        this.nameMap.set(name, this.heap.length - 1);
        this.bubbleUp(this.heap.length - 1);
        return "OK";
    }

    run() {
        if (this.heap.length === 0) return "IDLE";
        
        const top = this.heap[0];
        const last = this.heap.pop();
        this.nameMap.delete(top.name);

        if (this.heap.length > 0) {
            this.heap[0] = last;
            this.nameMap.set(last.name, 0);
            this.bubbleDown(0);
        }
        
        return top.name;
    }

    peek() {
        if (this.heap.length === 0) return "IDLE";
        return this.heap[0].name;
    }

    boost(name, delta) {
        if (!this.nameMap.has(name)) return "ERR";
        
        const idx = this.nameMap.get(name);
        const node = this.heap[idx];
        node.priority += BigInt(delta);
        node.seq = this.sequence++; // Update eligibility to "now"
        
        // Since both priority and seq changed, the node could move up or down
        this.bubbleUp(idx);
        // Re-fetch index because bubbleUp might have moved it
        const newIdx = this.nameMap.get(name);
        this.bubbleDown(newIdx);
        
        return "OK";
    }

    count() {
        return this.heap.length;
    }
}

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    const scheduler = new PriorityScheduler();
    let output = "";

    for (let line of lines) {
        line = line.trim();
        if (!line) continue;

        const parts = line.split(' ');
        const cmd = parts[0];

        if (cmd === 'ADD') {
            output += scheduler.add(parts[1], parts[2]) + "\n";
        } else if (cmd === 'RUN') {
            output += scheduler.run() + "\n";
        } else if (cmd === 'PEEK') {
            output += scheduler.peek() + "\n";
        } else if (cmd === 'BOOST') {
            output += scheduler.boost(parts[1], parts[2]) + "\n";
        } else if (cmd === 'COUNT') {
            output += scheduler.count() + "\n";
        }
    }
    process.stdout.write(output);
}

main();

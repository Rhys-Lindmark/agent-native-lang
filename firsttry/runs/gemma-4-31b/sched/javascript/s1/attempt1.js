"use strict";

const fs = require('fs');

/**
 * Priority Scheduler Simulation
 * 
 * To handle priority and tie-breaking (earliest eligible), we use a Max-Heap.
 * Each entry in the heap contains:
 * - priority: The current priority value.
 * - sequence: A monotonically increasing integer representing when the task
 *             last became eligible (via ADD or BOOST).
 * - name: The task name.
 * 
 * Since BOOST updates a priority and resets the tie-breaker, we use "Lazy Removal".
 * We keep a Map of the current valid priority and sequence for each name.
 * If the heap pops an entry that doesn't match the current state in the Map, it's stale.
 */

class PriorityQueue {
    constructor() {
        this.heap = [];
    }

    push(node) {
        this.heap.push(node);
        this.bubbleUp();
    }

    bubbleUp() {
        let index = this.heap.length - 1;
        while (index > 0) {
            let parentIndex = Math.floor((index - 1) / 2);
            if (this.compare(index, parentIndex) > 0) {
                [this.heap[index], this.heap[parentIndex]] = [this.heap[parentIndex], this.heap[index]];
                index = parentIndex;
            } else {
                break;
            }
        }
    }

    pop() {
        if (this.heap.length === 0) return null;
        const top = this.heap[0];
        const bottom = this.heap.pop();
        if (this.heap.length > 0) {
            this.heap[0] = bottom;
            this.bubbleDown();
        }
        return top;
    }

    bubbleDown() {
        let index = 0;
        const length = this.heap.length;
        while (true) {
            let left = 2 * index + 1;
            let right = 2 * index + 2;
            let swap = null;

            if (left < length) {
                if (this.compare(left, index) > 0) {
                    swap = left;
                }
            }

            if (right < length) {
                if (
                    (swap === null && this.compare(right, index) > 0) ||
                    (swap !== null && this.compare(right, left) > 0)
                ) {
                    swap = right;
                }
            }

            if (swap === null) break;
            [this.heap[index], this.heap[swap]] = [this.heap[swap], this.heap[index]];
            index = swap;
        }
    }

    compare(i, j) {
        const a = this.heap[i];
        const b = this.heap[j];
        // Higher priority wins
        if (a.priority !== b.priority) {
            return a.priority > b.priority ? 1 : -1;
        }
        // For equal priority, lower sequence (earlier) wins
        if (a.sequence !== b.sequence) {
            return a.sequence < b.sequence ? 1 : -1;
        }
        return 0;
    }

    peek() {
        return this.heap.length > 0 ? this.heap[0] : null;
    }

    isEmpty() {
        return this.heap.length === 0;
    }
}

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const pq = new PriorityQueue();
    const taskMap = new Map(); // name -> {priority, sequence}
    let globalSequence = 0;

    for (let line of lines) {
        line = line.trim();
        if (!line) continue;

        const parts = line.split(' ');
        const cmd = parts[0];

        if (cmd === 'ADD') {
            const name = parts[1];
            const p = BigInt(parts[2]);
            if (taskMap.has(name)) {
                process.stdout.write('ERR\n');
            } else {
                const seq = globalSequence++;
                const entry = { priority: p, sequence: seq, name: name };
                taskMap.set(name, { priority: p, sequence: seq });
                pq.push(entry);
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'RUN') {
            let found = false;
            while (!pq.isEmpty()) {
                const top = pq.pop();
                const current = taskMap.get(top.name);
                // Validate if this heap entry is the most recent version of the task
                if (current && current.priority === top.priority && current.sequence === top.sequence) {
                    process.stdout.write(top.name + '\n');
                    taskMap.delete(top.name);
                    found = true;
                    break;
                }
            }
            if (!found) process.stdout.write('IDLE\n');
        } else if (cmd === 'PEEK') {
            let found = false;
            while (!pq.isEmpty()) {
                const top = pq.peek();
                const current = taskMap.get(top.name);
                if (current && current.priority === top.priority && current.sequence === top.sequence) {
                    process.stdout.write(top.name + '\n');
                    found = true;
                    break;
                } else {
                    pq.pop(); // Remove stale entry
                }
            }
            if (!found) process.stdout.write('IDLE\n');
        } else if (cmd === 'BOOST') {
            const name = parts[1];
            const d = BigInt(parts[2]);
            if (!taskMap.has(name)) {
                process.stdout.write('ERR\n');
            } else {
                const current = taskMap.get(name);
                const newPriority = current.priority + d;
                const newSeq = globalSequence++;
                taskMap.set(name, { priority: newPriority, sequence: newSeq });
                pq.push({ priority: newPriority, sequence: newSeq, name: name });
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'COUNT') {
            process.stdout.write(taskMap.size + '\n');
        }
    }
}

solve();


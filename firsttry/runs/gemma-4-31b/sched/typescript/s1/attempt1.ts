import * as fs from 'node:fs';
import * as readline from 'node:readline';

/**
 * Priority Scheduler Simulation
 * 
 * Requirements:
 * - Max priority: High value wins.
 * - Tie-breaker: Earliest eligibility wins.
 * - BOOST: Updates priority and resets eligibility to "now".
 * 
 * Data Structure:
 * - A Map for O(1) lookup by name.
 * - A Max-Heap for O(log N) extraction of the highest priority.
 * - Since we need to update priorities (BOOST), we use "lazy deletion" 
 *   in the heap. We track a 'version' or 'timestamp' for each task.
 */

interface Task {
    name: string;
    priority: bigint;
    version: number;
}

class PriorityQueue {
    private heap: Task[] = [];

    push(task: Task) {
        this.heap.push(task);
        this.bubbleUp(this.heap.length - 1);
    }

    pop(): Task | undefined {
        if (this.heap.length === 0) return undefined;
        const top = this.heap[0];
        const last = this.heap.pop()!;
        if (this.heap.length > 0) {
            this.heap[0] = last;
            this.bubbleDown(0);
        }
        return top;
    }

    peek(): Task | undefined {
        return this.heap[0];
    }

    private compare(a: Task, b: Task): number {
        if (a.priority > b.priority) return 1;
        if (a.priority < b.priority) return -1;
        // For equal priority, the one with the smaller version (earlier eligibility) wins
        if (a.version < b.version) return 1;
        if (a.version > b.version) return -1;
        return 0;
    }

    private bubbleUp(index: number) {
        while (index > 0) {
            const parent = (index - 1) >> 1;
            if (this.compare(this.heap[index], this.heap[parent]) > 0) {
                [this.heap[index], this.heap[parent]] = [this.heap[parent], this.heap[index]];
                index = parent;
            } else break;
        }
    }

    private bubbleDown(index: number) {
        while (true) {
            let largest = index;
            const left = (index << 1) + 1;
            const right = (index << 1) + 2;

            if (left < this.heap.length && this.compare(this.heap[left], this.heap[largest]) > 0) {
                largest = left;
            }
            if (right < this.heap.length && this.compare(this.heap[right], this.heap[largest]) > 0) {
                largest = right;
            }
            if (largest !== index) {
                [this.heap[index], this.heap[largest]] = [this.heap[largest], this.heap[index]];
                index = largest;
            } else break;
        }
    }

    get length(): number {
        return this.heap.length;
    }
}

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    const taskMap = new Map<string, { priority: bigint; version: number }>();
    const pq = new PriorityQueue();
    let globalVersion = 0;
    let activeCount = 0;

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        const parts = trimmed.split(' ');
        const cmd = parts[0];

        if (cmd === 'ADD') {
            const name = parts[1];
            const p = BigInt(parts[2]);
            if (taskMap.has(name)) {
                process.stdout.write('ERR\n');
            } else {
                const version = globalVersion++;
                taskMap.set(name, { priority: p, version });
                pq.push({ name, priority: p, version });
                activeCount++;
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'RUN') {
            let found = false;
            while (pq.length > 0) {
                const top = pq.pop()!;
                const current = taskMap.get(top.name);
                // Check if this heap entry is the most recent version of the task
                if (current && current.version === top.version) {
                    process.stdout.write(`${top.name}\n`);
                    taskMap.delete(top.name);
                    activeCount--;
                    found = true;
                    break;
                }
            }
            if (!found) {
                process.stdout.write('IDLE\n');
            }
        } else if (cmd === 'PEEK') {
            let found = false;
            while (pq.length > 0) {
                const top = pq.peek()!;
                const current = taskMap.get(top.name);
                if (current && current.version === top.version) {
                    process.stdout.write(`${top.name}\n`);
                    found = true;
                    break;
                } else {
                    // Remove stale entry from heap
                    pq.pop();
                }
            }
            if (!found) {
                process.stdout.write('IDLE\n');
            }
        } else if (cmd === 'BOOST') {
            const name = parts[1];
            const d = BigInt(parts[2]);
            const task = taskMap.get(name);
            if (!task) {
                process.stdout.write('ERR\n');
            } else {
                const newPriority = task.priority + d;
                const newVersion = globalVersion++;
                taskMap.set(name, { priority: newPriority, version: newVersion });
                pq.push({ name, priority: newPriority, version: newVersion });
                process.stdout.write('OK\n');
            }
        } else if (cmd === 'COUNT') {
            process.stdout.write(`${activeCount}\n`);
        }
    }
}

main().catch(() => process.exit(0));

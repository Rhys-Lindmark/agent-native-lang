import * as readline from 'node:readline';

/**
 * The priority scheduler requires:
 * 1. Highest priority wins.
 * 2. Tie-break: Earliest eligibility (arrival time or last BOOST time).
 * 
 * Since we need to support BOOST (updating priority and moving to the 
 * end of the tie-break queue), we use a Max-Heap. 
 * To handle updates efficiently, we use a Map to track indices and 
 * "lazy deletion" or "re-heapify". Given the constraints and the 
 * "eligible now" rule, we track a global sequence counter for arrival/boost.
 */

interface Task {
    name: string;
    priority: bigint;
    sequence: number;
}

class PriorityScheduler {
    private heap: Task[] = [];
    private nameMap: Map<string, number> = new Map(); // name -> index in heap
    private seqCounter: number = 0;

    private swap(i: number, j: number) {
        [this.heap[i], this.heap[j]] = [this.heap[j], this.heap[i]];
        this.nameMap.set(this.heap[i].name, i);
        this.nameMap.set(this.heap[j].name, j);
    }

    private compare(i: number, j: number): number {
        const a = this.heap[i];
        const b = this.heap[j];
        if (a.priority > b.priority) return 1;
        if (a.priority < b.priority) return -1;
        // Tie-break: Lower sequence number means eligible earlier
        return b.sequence - a.sequence; 
    }

    private siftUp(idx: number) {
        while (idx > 0) {
            const parent = (idx - 1) >> 1;
            if (this.compare(idx, parent) > 0) {
                this.swap(idx, parent);
                idx = parent;
            } else {
                break;
            }
        }
    }

    private siftDown(idx: number) {
        while (true) {
            let largest = idx;
            const left = 2 * idx + 1;
            const right = 2 * idx + 2;
            if (left < this.heap.length && this.compare(left, largest) > 0) largest = left;
            if (right < this.heap.length && this.compare(right, largest) > 0) largest = right;
            if (largest !== idx) {
                this.swap(idx, largest);
                idx = largest;
            } else {
                break;
            }
        }
    }

    add(name: string, p: bigint) {
        if (this.nameMap.has(name)) {
            process.stdout.write("ERR\n");
            return;
        }
        const task: Task = { name, priority: p, sequence: this.seqCounter++ };
        this.heap.push(task);
        const idx = this.heap.length - 1;
        this.nameMap.set(name, idx);
        this.siftUp(idx);
        process.stdout.write("OK\n");
    }

    run() {
        if (this.heap.length === 0) {
            process.stdout.write("IDLE\n");
            return;
        }
        const root = this.heap[0];
        process.stdout.write(root.name + "\n");
        
        this.nameMap.delete(root.name);
        if (this.heap.length > 1) {
            this.heap[0] = this.heap.pop()!;
            this.nameMap.set(this.heap[0].name, 0);
            this.siftDown(0);
        } else {
            this.heap.pop();
        }
    }

    peek() {
        if (this.heap.length === 0) {
            process.stdout.write("IDLE\n");
        } else {
            process.stdout.write(this.heap[0].name + "\n");
        }
    }

    boost(name: string, d: bigint) {
        const idx = this.nameMap.get(name);
        if (idx === undefined) {
            process.stdout.write("ERR\n");
            return;
        }
        const task = this.heap[idx];
        task.priority += d;
        task.sequence = this.seqCounter++;
        
        // Since priority and sequence both changed, we must re-position
        // A simple way is to sift up then sift down
        this.siftUp(idx);
        // Find new index because siftUp might have moved it
        const newIdx = this.nameMap.get(name)!;
        this.siftDown(newIdx);
        process.stdout.write("OK\n");
    }

    count() {
        process.stdout.write(this.heap.length.toString() + "\n");
    }
}

const scheduler = new PriorityScheduler();
const rl = readline.createInterface({
    input: process.stdin,
    terminal: false
});

rl.on('line', (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    const tokens = trimmed.split(' ');
    const cmd = tokens[0];

    if (cmd === 'ADD') {
        const name = tokens[1];
        const p = BigInt(tokens[2]);
        scheduler.add(name, p);
    } else if (cmd === 'RUN') {
        scheduler.run();
    } else if (cmd === 'PEEK') {
        scheduler.peek();
    } else if (cmd === 'BOOST') {
        const name = tokens[1];
        const d = BigInt(tokens[2]);
        scheduler.boost(name, d);
    } else if (cmd === 'COUNT') {
        scheduler.count();
    }
});

rl.on('close', () => {
    process.exit(0);
});

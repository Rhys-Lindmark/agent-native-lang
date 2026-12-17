/// <reference types="node" />

import * as fs from 'node:fs';

type Task = {
    name: string;
    priority: bigint;
    timestamp: number;
    index: number;
};

class PriorityScheduler {
    private tasks: Map<string, Task> = new Map();
    private heap: Task[] = [];
    private counter: number = 0;

    private push(task: Task): void {
        this.heap.push(task);
        this.bubbleUp(this.heap.length - 1);
    }

    private pop(): Task | undefined {
        if (this.heap.length === 0) return undefined;
        const root = this.heap[0];
        const last = this.heap.pop()!;
        if (this.heap.length > 0) {
            this.heap[0] = last;
            this.sinkDown(0);
        }
        return root;
    }

    private peek(): Task | undefined {
        return this.heap[0];
    }

    private bubbleUp(index: number): void {
        let current = index;
        while (current > 0) {
            const parent = Math.floor((current - 1) / 2);
            if (this.compare(this.heap[current], this.heap[parent]) >= 0) break;
            [this.heap[current], this.heap[parent]] = [this.heap[parent], this.heap[current]];
            current = parent;
        }
    }

    private sinkDown(index: number): void {
        let current = index;
        while (true) {
            const left = 2 * current + 1;
            const right = 2 * current + 2;
            let smallest = current;

            if (left < this.heap.length && this.compare(this.heap[left], this.heap[smallest]) < 0) {
                smallest = left;
            }
            if (right < this.heap.length && this.compare(this.heap[right], this.heap[smallest]) < 0) {
                smallest = right;
            }

            if (smallest === current) break;

            [this.heap[current], this.heap[smallest]] = [this.heap[smallest], this.heap[current]];
            current = smallest;
        }
    }

    private compare(a: Task, b: Task): number {
        const priCmp = a.priority === b.priority ? a.timestamp - b.timestamp : Number(a.priority - b.priority);
        return priCmp;
    }

    add(name: string, priority: bigint): 'OK' | 'ERR' {
        if (this.tasks.has(name)) return 'ERR';
        const task: Task = {
            name,
            priority,
            timestamp: this.counter++,
            index: this.heap.length,
        };
        this.tasks.set(name, task);
        this.push(task);
        return 'OK';
    }

    run(): string {
        const task = this.pop();
        if (!task) return 'IDLE';
        this.tasks.delete(task.name);
        return task.name;
    }

    peek(): string {
        const task = this.peek();
        return task ? task.name : 'IDLE';
    }

    boost(name: string, delta: bigint): 'OK' | 'ERR' {
        const task = this.tasks.get(name);
        if (!task) return 'ERR';
        this.tasks.delete(name);
        task.priority += delta;
        this.tasks.set(name, task);
        this.push(task);
        return 'OK';
    }

    count(): number {
        return this.tasks.size;
    }
}

function main(): void {
    const scheduler = new PriorityScheduler();
    const input = fs.readFileSync(0, 'utf-8');
    for (const line of input.split('\n')) {
        if (line.trim() === '') continue;
        const parts = line.split(' ');
        const cmd = parts[0];
        if (cmd === 'ADD') {
            const name = parts[1];
            const priority = BigInt(parts[2]);
            console.log(scheduler.add(name, priority));
        } else if (cmd === 'RUN') {
            console.log(scheduler.run());
        } else if (cmd === 'PEEK') {
            console.log(scheduler.peek());
        } else if (cmd === 'BOOST') {
            const name = parts[1];
            const delta = BigInt(parts[2]);
            console.log(scheduler.boost(name, delta));
        } else if (cmd === 'COUNT') {
            console.log(scheduler.count());
        }
    }
}

main();

import * as readline from 'readline';

interface Task {
    name: string;
    priority: number; // Use number, but be careful with precision if values exceed 2^53. 
                      // The problem states priorities can grow well beyond 32-bit range.
                      // JS Number is double-precision float, safe integers up to 2^53 - 1 (~9e15).
                      // Given constraints (20000 commands, |d| <= 2*10^9), max priority change is ~4e13, which fits in safe integer range.
    eligibleTime: number; // Logical clock for tie-breaking
}

class PriorityScheduler {
    private tasks: Map<string, Task>;
    private heap: Task[];
    private logicalClock: number;

    constructor() {
        this.tasks = new Map();
        this.heap = [];
        this.logicalClock = 0;
    }

    private compare(a: Task, b: Task): number {
        // Higher priority comes first
        if (a.priority !== b.priority) {
            return b.priority - a.priority;
        }
        // Earlier eligible time comes first
        return a.eligibleTime - b.eligibleTime;
    }

    private swap(i: number, j: number): void {
        const temp = this.heap[i];
        this.heap[i] = this.heap[j];
        this.heap[j] = temp;
    }

    private siftUp(index: number): void {
        while (index > 0) {
            const parentIndex = Math.floor((index - 1) / 2);
            if (this.compare(this.heap[index], this.heap[parentIndex]) < 0) {
                this.swap(index, parentIndex);
                index = parentIndex;
            } else {
                break;
            }
        }
    }

    private siftDown(index: number): void {
        const length = this.heap.length;
        while (true) {
            let largest = index;
            const left = 2 * index + 1;
            const right = 2 * index + 2;

            if (left < length && this.compare(this.heap[left], this.heap[largest]) < 0) {
                largest = left;
            }
            if (right < length && this.compare(this.heap[right], this.heap[largest]) < 0) {
                largest = right;
            }

            if (largest !== index) {
                this.swap(index, largest);
                index = largest;
            } else {
                break;
            }
        }
    }

    private insert(task: Task): void {
        this.heap.push(task);
        this.siftUp(this.heap.length - 1);
    }

    private removeTop(): Task | undefined {
        if (this.heap.length === 0) {
            return undefined;
        }
        const top = this.heap[0];
        const last = this.heap.pop();
        if (this.heap.length > 0 && last) {
            this.heap[0] = last;
            this.siftDown(0);
        }
        return top;
    }

    public add(name: string, priority: number): string {
        if (this.tasks.has(name)) {
            return "ERR";
        }
        this.logicalClock++;
        const task: Task = {
            name,
            priority,
            eligibleTime: this.logicalClock
        };
        this.tasks.set(name, task);
        this.insert(task);
        return "OK";
    }

    public run(): string {
        if (this.heap.length === 0) {
            return "IDLE";
        }
        
        // We need to find the valid top of the heap because some entries might have been removed via BOOST logic?
        // Actually, my implementation strategy for BOOST needs clarification.
        // Strategy: When BOOST happens, we update the priority and eligibleTime of the existing task object.
        // Since we are using an array-based binary heap, updating an element in place breaks the heap property.
        // Option 1: Rebuild heap after every operation (too slow for 20k ops? O(N log N) per op -> 20k * 20k * log... maybe okay? 4e8 operations might be tight.)
        // Option 2: Lazy deletion. Mark old entry as invalid, push new entry.
        
        // Let's use Lazy Deletion.
        // Each task in the heap has a reference to its current state or we check against the map.
        // But the heap stores objects. If I modify the object in the map, the heap doesn't know it's out of order unless I re-heapify.
        
        // Better approach for Lazy Deletion:
        // Store { taskRef, version } in heap? Or just store the Task object itself, but when we BOOST, we create a NEW Task object with updated fields and push that into the heap.
        // The old Task object remains in the heap but is considered "stale".
        // How to detect stale? 
        // We can keep a `currentTask` pointer in the Map.
        // When popping from heap, check if `heapItem === map.get(heapItem.name)`. If not, discard and pop again.
        
        while (this.heap.length > 0) {
            const candidate = this.heap[0];
            const current = this.tasks.get(candidate.name);
            
            // If the task no longer exists (removed by RUN?) - shouldn't happen if we clean up properly, but safe check.
            // If the candidate in heap is not the same object as the one in the map, it's stale.
            if (!current || current !== candidate) {
                this.removeTop(); // Remove stale entry
                continue;
            }
            
            // Valid top found
            this.removeTop();
            this.tasks.delete(candidate.name);
            return candidate.name;
        }
        
        return "IDLE";
    }

    public peek(): string {
        while (this.heap.length > 0) {
            const candidate = this.heap[0];
            const current = this.tasks.get(candidate.name);
            
            if (!current || current !== candidate) {
                this.removeTop();
                continue;
            }
            
            return candidate.name;
        }
        return "IDLE";
    }

    public boost(name: string, d: number): string {
        const task = this.tasks.get(name);
        if (!task) {
            return "ERR";
        }
        
        this.logicalClock++;
        
        // Create a new task object with updated properties
        // This effectively invalidates the old entry in the heap (lazy deletion)
        const newTask: Task = {
            name: task.name,
            priority: task.priority + d,
            eligibleTime: this.logicalClock
        };
        
        // Update the map to point to the new task object
        this.tasks.set(name, newTask);
        
        // Insert the new task into the heap
        this.insert(newTask);
        
        return "OK";
    }

    public count(): number {
        return this.tasks.size;
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

const scheduler = new PriorityScheduler();

rl.on('line', (line: string) => {
    if (line.trim() === '') {
        return;
    }
    
    const parts = line.split(' ');
    const command = parts[0];
    
    let output = "";
    
    switch (command) {
        case 'ADD': {
            const name = parts[1];
            const p = parseInt(parts[2], 10);
            output = scheduler.add(name, p);
            break;
        }
        case 'RUN': {
            output = scheduler.run();
            break;
        }
        case 'PEEK': {
            output = scheduler.peek();
            break;
        }
        case 'BOOST': {
            const name = parts[1];
            const d = parseInt(parts[2], 10);
            output = scheduler.boost(name, d);
            break;
        }
        case 'COUNT': {
            output = scheduler.count().toString();
            break;
        }
        default: {
            // Should not happen based on spec
            output = "ERR";
        }
    }
    
    console.log(output);
});

rl.on('close', () => {
    process.exit(0);
});

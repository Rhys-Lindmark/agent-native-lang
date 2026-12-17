const fs = require('fs');

function solve() {
    const input = fs.readFileSync('/dev/stdin', 'utf8');
    const lines = input.split('\n');
    
    // Parse all tasks and dependencies
    const deps = new Map(); // task -> Set of dependencies
    const allTasks = new Set();
    
    for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed) continue;
        
        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) continue;
        
        const name = trimmed.substring(0, colonIndex).trim();
        const depStr = trimmed.substring(colonIndex + 1).trim();
        
        if (!name) continue;
        
        allTasks.add(name);
        
        if (!deps.has(name)) {
            deps.set(name, new Set());
        }
        
        if (depStr) {
            const depNames = depStr.split(/\s+/).filter(d => d.length > 0);
            for (const dep of depNames) {
                deps.get(name).add(dep);
                allTasks.add(dep);
            }
        }
    }
    
    // Ensure all tasks have an entry in deps (even if empty)
    for (const task of allTasks) {
        if (!deps.has(task)) {
            deps.set(task, new Set());
        }
    }
    
    // Kahn's algorithm for topological sort with lexicographic ordering
    // Calculate in-degrees: number of dependencies each task has
    const inDegree = new Map();
    // Also need reverse graph: which tasks depend on a given task
    const dependents = new Map();
    
    for (const task of allTasks) {
        inDegree.set(task, 0);
        dependents.set(task, []);
    }
    
    for (const [task, depSet] of deps.entries()) {
        for (const dep of depSet) {
            inDegree.set(task, inDegree.get(task) + 1);
            dependents.get(dep).push(task);
        }
    }
    
    // Collect all tasks with in-degree 0 into a priority queue (min-heap by lexicographic order)
    // Since we need lexicographically smallest first, we can use a sorted array or a heap.
    // For simplicity and correctness, let's use a simple approach: maintain a set of ready tasks and pick the min each time.
    // Or better: use a min-heap. Let's implement a simple min-heap.
    
    class MinHeap {
        constructor(compare) {
            this.heap = [];
            this.compare = compare;
        }
        
        push(val) {
            this.heap.push(val);
            this._bubbleUp(this.heap.length - 1);
        }
        
        pop() {
            if (this.heap.length === 0) return null;
            const top = this.heap[0];
            const last = this.heap.pop();
            if (this.heap.length > 0) {
                this.heap[0] = last;
                this._sinkDown(0);
            }
            return top;
        }
        
        size() {
            return this.heap.length;
        }
        
        _bubbleUp(idx) {
            while (idx > 0) {
                const parentIdx = Math.floor((idx - 1) / 2);
                if (this.compare(this.heap[idx], this.heap[parentIdx]) < 0) {
                    [this.heap[idx], this.heap[parentIdx]] = [this.heap[parentIdx], this.heap[idx]];
                    idx = parentIdx;
                } else {
                    break;
                }
            }
        }
        
        _sinkDown(idx) {
            const length = this.heap.length;
            while (true) {
                let leftChildIdx = 2 * idx + 1;
                let rightChildIdx = 2 * idx + 2;
                let smallest = idx;
                
                if (leftChildIdx < length && this.compare(this.heap[leftChildIdx], this.heap[smallest]) < 0) {
                    smallest = leftChildIdx;
                }
                if (rightChildIdx < length && this.compare(this.heap[rightChildIdx], this.heap[smallest]) < 0) {
                    smallest = rightChildIdx;
                }
                
                if (smallest !== idx) {
                    [this.heap[idx], this.heap[smallest]] = [this.heap[smallest], this.heap[idx]];
                    idx = smallest;
                } else {
                    break;
                }
            }
        }
    }
    
    // Lexicographic comparison by byte value (which is default string comparison in JS for ASCII)
    const cmp = (a, b) => {
        if (a < b) return -1;
        if (a > b) return 1;
        return 0;
    };
    
    const heap = new MinHeap(cmp);
    
    for (const [task, degree] of inDegree.entries()) {
        if (degree === 0) {
            heap.push(task);
        }
    }
    
    const result = [];
    let processedCount = 0;
    
    while (heap.size() > 0) {
        const task = heap.pop();
        result.push(task);
        processedCount++;
        
        // Reduce in-degree of all dependents
        for (const dependent of dependents.get(task)) {
            inDegree.set(dependent, inDegree.get(dependent) - 1);
            if (inDegree.get(dependent) === 0) {
                heap.push(dependent);
            }
        }
    }
    
    if (processedCount !== allTasks.size) {
        console.log('CYCLE');
    } else {
        console.log(result.join('\n'));
    }
}

solve();
process.exit(0);

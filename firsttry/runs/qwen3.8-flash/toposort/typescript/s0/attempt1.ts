import * as fs from 'fs';

function main(): void {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split('\n');

    // Map: task name -> set of dependencies (task names)
    const depsMap = new Map<string, Set<string>>();
    // All tasks that appear anywhere (as left side or in dependency lists)
    const allTasks = new Set<string>();

    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '') continue;

        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) continue;

        const name = trimmed.substring(0, colonIndex).trim();
        if (name === '') continue;

        const depPart = trimmed.substring(colonIndex + 1).trim();
        const depList: string[] = depPart === '' ? [] : depPart.split(/\s+/);

        if (!depsMap.has(name)) {
            depsMap.set(name, new Set());
        }
        const existingDeps = depsMap.get(name)!;

        for (const dep of depList) {
            const d = dep.trim();
            if (d !== '') {
                existingDeps.add(d);
                allTasks.add(d);
            }
        }
        allTasks.add(name);
    }

    if (allTasks.size === 0) {
        return;
    }

    // Build adjacency list and in-degree count
    // Edge: dep -> task (dep must come before task)
    const adj = new Map<string, string[]>();
    const inDegree = new Map<string, number>();

    for (const task of allTasks) {
        adj.set(task, []);
        inDegree.set(task, 0);
    }

    for (const [task, deps] of depsMap.entries()) {
        for (const dep of deps) {
            if (allTasks.has(dep)) {
                adj.get(dep)!.push(task);
                inDegree.set(task, (inDegree.get(task) || 0) + 1);
            }
        }
    }

    // Topological sort using Kahn's algorithm with min-heap behavior via sorting ready list
    // We need to pick lexicographically smallest among ready nodes.
    // Use a sorted array or priority queue. Since we can't import packages, use simple approach:
    // maintain a list of ready nodes, always pick the smallest.

    const ready: string[] = [];
    for (const task of allTasks) {
        if ((inDegree.get(task) || 0) === 0) {
            ready.push(task);
        }
    }

    // Sort ready initially and keep it sorted by inserting in order
    ready.sort();

    const result: string[] = [];
    let processedCount = 0;

    while (ready.length > 0) {
        // Pick the first (smallest) since ready is kept sorted
        const current = ready.shift()!;
        result.push(current);
        processedCount++;

        for (const neighbor of adj.get(current) || []) {
            const deg = (inDegree.get(neighbor) || 0) - 1;
            inDegree.set(neighbor, deg);
            if (deg === 0) {
                // Insert into ready maintaining sorted order
                insertSorted(ready, neighbor);
            }
        }
    }

    if (processedCount !== allTasks.size) {
        console.log('CYCLE');
    } else {
        for (const task of result) {
            console.log(task);
        }
    }
}

function insertSorted(arr: string[], item: string): void {
    // Binary search for insertion point
    let lo = 0;
    let hi = arr.length;
    while (lo < hi) {
        const mid = (lo + hi) >>> 1;
        if (arr[mid] < item) {
            lo = mid + 1;
        } else {
            hi = mid;
        }
    }
    arr.splice(lo, 0, item);
}

main();

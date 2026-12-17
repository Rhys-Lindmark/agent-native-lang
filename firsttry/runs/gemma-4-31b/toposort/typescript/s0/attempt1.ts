import * as readline from 'node:readline';
import * as fs from 'node:fs';

/**
 * The goal is to perform a topological sort on a directed graph where
 * nodes are tasks and edges are dependencies.
 * To satisfy the "lexicographically smallest" requirement, we use a 
 * Min-Priority Queue (or simply sort the available candidates) for 
 * Kahn's algorithm.
 */

async function main() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    const adj = new Map<string, Set<string>>(); // task -> tasks that depend on it
    const inDegree = new Map<string, number>(); // task -> number of dependencies
    const allTasks = new Set<string>();

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        const parts = trimmed.split(':');
        if (parts.length < 1) continue;

        const taskName = parts[0].trim();
        if (!taskName) continue;

        allTasks.add(taskName);
        if (!inDegree.has(taskName)) inDegree.set(taskName, 0);

        const depsPart = parts[1] || "";
        const deps = depsPart.trim().split(/\s+/).filter(d => d.length > 0);

        for (const dep of deps) {
            allTasks.add(dep);
            if (!inDegree.has(dep)) inDegree.set(dep, 0);

            // Check if this dependency was already added for this specific task
            // to avoid double-counting in-degree for the same dependency
            const currentDepsOfTask = new Set<string>(); // This is local to the line, 
            // but the problem says "union" of dependencies across lines.
        }
    }
}

// Since we need to handle the "union" of dependencies across multiple lines 
// for the same name, we first aggregate everything.
async function run() {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    const taskDeps = new Map<string, Set<string>>();
    const allTasks = new Set<string>();

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) continue;

        const name = trimmed.substring(0, colonIndex).trim();
        if (!name) continue;

        const depsStr = trimmed.substring(colonIndex + 1).trim();
        const deps = depsStr ? depsStr.split(/\s+/) : [];

        allTasks.add(name);
        if (!taskDeps.has(name)) taskDeps.set(name, new Set());
        const nameDeps = taskDeps.get(name)!;

        for (const d of deps) {
            if (d) {
                allTasks.add(d);
                nameDeps.add(d);
            }
        }
    }

    if (allTasks.size === 0) return;

    const adj = new Map<string, string[]>();
    const inDegree = new Map<string, number>();

    for (const task of allTasks) {
        inDegree.set(task, 0);
        adj.set(task, []);
    }

    for (const [task, deps] of taskDeps.entries()) {
        for (const dep of deps) {
            // Edge is dep -> task (dep must come first)
            adj.get(dep)!.push(task);
            inDegree.set(task, (inDegree.get(task) || 0) + 1);
        }
    }

    // Kahn's Algorithm
    const queue: string[] = [];
    for (const task of allTasks) {
        if (inDegree.get(task) === 0) {
            queue.push(task);
        }
    }

    // To ensure lexicographical order, we sort the initial queue
    queue.sort();

    const result: string[] = [];
    
    // We use a sorted list as a priority queue
    // Since we need the smallest available task, we always pick the min from the current set
    const available = [...queue];

    while (available.length > 0) {
        // Sort to pick the lexicographically smallest
        available.sort();
        const current = available.shift()!;
        result.push(current);

        const neighbors = adj.get(current) || [];
        for (const neighbor of neighbors) {
            const newDeg = (inDegree.get(neighbor) || 0) - 1;
            inDegree.set(neighbor, newDeg);
            if (newDeg === 0) {
                available.push(neighbor);
            }
        }
    }

    if (result.length < allTasks.size) {
        process.stdout.write("CYCLE\n");
    } else {
        process.stdout.write(result.join('\n') + '\n');
    }
}

run().catch(() => process.exit(0));

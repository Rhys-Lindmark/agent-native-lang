"use strict";

const fs = require('fs');

/**
 * The goal is to perform a topological sort on a directed graph where
 * edges go from dependency -> task.
 * To handle the lexicographical requirement, we use a min-priority queue 
 * (or simply sort the available candidates) to pick the smallest name.
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    if (!input.trim()) return;

    const adj = new Map(); // task -> set of tasks that depend on it
    const inDegree = new Map(); // task -> number of dependencies
    const allTasks = new Set();

    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        line = line.trim();
        if (!line) continue;

        const parts = line.split(':');
        if (parts.length < 1) continue;

        const taskName = parts[0].trim();
        if (!taskName) continue;

        allTasks.add(taskName);
        if (!inDegree.has(taskName)) inDegree.set(taskName, 0);

        const depsPart = parts[1] ? parts[1].trim() : "";
        const deps = depsPart.split(/\s+/).filter(d => d.length > 0);

        for (const dep of deps) {
            allTasks.add(dep);
            if (!inDegree.has(dep)) inDegree.set(dep, 0);
            
            // Avoid counting the same dependency twice for the same task
            // since the problem says dependencies are the union.
            // We use a temporary set per task or handle it by tracking added edges.
        }
        
        // To handle "union of dependencies" correctly across multiple lines for one task:
        // We store the dependencies in a set first.
    }

    // Re-parsing properly to handle the "union" and "multiple lines" requirement
    const taskDeps = new Map(); // task -> Set of dependencies
    for (let line of lines) {
        line = line.trim();
        if (!line) continue;
        const parts = line.split(':');
        const taskName = parts[0].trim();
        if (!taskName) continue;
        
        if (!taskDeps.has(taskName)) taskDeps.set(taskName, new Set());
        const depsPart = parts[1] ? parts[1].trim() : "";
        const deps = depsPart.split(/\s+/).filter(d => d.length > 0);
        for (const d of deps) {
            taskDeps.get(taskName).add(d);
        }
    }

    // Now build the graph and in-degree counts
    const finalAdj = new Map();
    const finalInDegree = new Map();
    const universe = new Set();

    // Initialize universe with all mentioned tasks
    for (const [task, deps] of taskDeps) {
        universe.add(task);
        for (const d of deps) universe.add(d);
    }

    for (const task of universe) {
        finalInDegree.set(task, 0);
        finalAdj.set(task, []);
    }

    for (const [task, deps] of taskDeps) {
        for (const d of deps) {
            // Edge: d -> task (d must come before task)
            finalAdj.get(d).push(task);
            finalInDegree.set(task, finalInDegree.get(task) + 1);
        }
    }

    // Kahn's Algorithm with Lexicographical Order
    const queue = [];
    for (const task of universe) {
        if (finalInDegree.get(task) === 0) {
            queue.push(task);
        }
    }
    queue.sort();

    const result = [];
    while (queue.length > 0) {
        // Pick the lexicographically smallest available task
        const u = queue.shift();
        result.push(u);

        const neighbors = finalAdj.get(u) || [];
        for (const v of neighbors) {
            finalInDegree.set(v, finalInDegree.get(v) - 1);
            if (finalInDegree.get(v) === 0) {
                queue.push(v);
            }
        }
        queue.sort();
    }

    if (result.length < universe.size) {
        process.stdout.write("CYCLE\n");
    } else {
        process.stdout.write(result.join('\n') + (result.length > 0 ? '\n' : ''));
    }
}

solve();

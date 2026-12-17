"use strict";

const fs = require('fs');

/**
 * The problem is a Topological Sort problem.
 * We need to order tasks such that dependencies come before the tasks.
 * Among available tasks, the lexicographically smallest must be chosen (Kahn's Algorithm with a Min-Priority Queue).
 */

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    if (!input.trim()) return;

    const adj = {}; // task -> tasks that depend on it
    const inDegree = {}; // task -> number of dependencies
    const allTasks = new Set();

    const lines = input.split(/\r?\n/);

    for (let line of lines) {
        line = line.trim();
        if (!line) continue;

        // Split by first colon
        const colonIndex = line.indexOf(':');
        if (colonIndex === -1) continue;

        const taskName = line.substring(0, colonIndex).trim();
        if (!taskName) continue;

        const depsPart = line.substring(colonIndex + 1).trim();
        const deps = depsPart ? depsPart.split(/\s+/) : [];

        allTasks.add(taskName);
        if (!(taskName in inDegree)) inDegree[taskName] = 0;

        for (const dep of deps) {
            if (!dep) continue;
            allTasks.add(dep);
            if (!(dep in inDegree)) inDegree[dep] = 0;
            if (!(dep in adj)) adj[dep] = [];
            
            adj[dep].push(taskName);
            inDegree[taskName]++;
        }
    }

    const sortedTasks = Array.from(allTasks).sort();
    const queue = []; // We will use this as a sorted list to act as a priority queue

    // Initialize queue with tasks that have no dependencies
    for (const task of sortedTasks) {
        if (inDegree[task] === 0) {
            queue.push(task);
        }
    }
    
    // Sort initially to maintain lexicographical order
    queue.sort();

    const result = [];
    let processedCount = 0;

    while (queue.length > 0) {
        // Pop the lexicographically smallest task
        const current = queue.shift();
        result.push(current);
        processedCount++;

        const neighbors = adj[current] || [];
        for (const neighbor of neighbors) {
            inDegree[neighbor]--;
            if (inDegree[neighbor] === 0) {
                queue.push(neighbor);
                // Re-sort to ensure we always pick the smallest available task
                queue.sort();
            }
        }
    }

    if (processedCount !== allTasks.size) {
        process.stdout.write("CYCLE\n");
    } else {
        process.stdout.write(result.join('\n') + (result.length > 0 ? '\n' : ''));
    }
}

solve();

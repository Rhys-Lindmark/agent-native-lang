const fs = require('fs');

function main() {
    const input = fs.readFileSync(0, 'utf-8');
    const lines = input.split('\n');

    const tasks = new Set();
    const dependents = new Map(); // task -> set of tasks that depend on it
    const dependencies = new Map(); // task -> set of its dependencies

    // Parse input
    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '') continue;

        const parts = trimmed.split(':');
        if (parts.length !== 2) continue;

        const name = parts[0].trim();
        const deps = parts[1].trim().split(/\s+/).filter(dep => dep !== '');

        tasks.add(name);
        for (const dep of deps) {
            tasks.add(dep);
            if (!dependents.has(dep)) {
                dependents.set(dep, new Set());
            }
            dependents.get(dep).add(name);
        }
        dependencies.set(name, new Set(deps));
    }

    // Kahn's algorithm for topological sort
    const result = [];
    const inDegree = new Map();
    const queue = [];

    // Initialize in-degree for all tasks
    for (const task of tasks) {
        inDegree.set(task, 0);
    }

    // Calculate in-degrees
    for (const [task, deps] of dependencies) {
        for (const dep of deps) {
            inDegree.set(task, inDegree.get(task) + 1);
        }
    }

    // Initialize queue with tasks having zero in-degree
    for (const [task, degree] of inDegree) {
        if (degree === 0) {
            queue.push(task);
        }
    }

    // Process queue
    while (queue.length > 0) {
        // Sort lexicographically for prioritization
        queue.sort((a, b) => a.localeCompare(b));
        const current = queue.shift();
        result.push(current);

        // Reduce in-degree of dependents
        if (dependents.has(current)) {
            for (const dependent of dependents.get(current)) {
                inDegree.set(dependent, inDegree.get(dependent) - 1);
                if (inDegree.get(dependent) === 0) {
                    queue.push(dependent);
                }
            }
        }
    }

    // Check for cycles
    if (result.length !== tasks.size) {
        console.log('CYCLE');
    } else {
        for (const task of result) {
            console.log(task);
        }
    }
}

main();

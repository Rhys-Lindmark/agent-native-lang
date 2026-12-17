/// <reference types="node" />

import { stdin, stdout } from 'node:process';

type TaskMap = Map<string, Set<string>>;
type Graph = Map<string, Set<string>>;

function main() {
    const taskMap: TaskMap = new Map();
    let hasCycle = false;

    // Read input and build task map
    stdin.setEncoding('utf8');
    stdin.on('data', (chunk) => {
        const lines = chunk.toString().split('\n');
        for (const line of lines) {
            if (line.trim() === '') continue;

            const [name, ...deps] = line.split(':');
            const task = name.trim();
            if (!task) continue;

            if (!taskMap.has(task)) {
                taskMap.set(task, new Set());
            }

            for (const dep of deps.join(':').split(/\s+/)) {
                if (dep) {
                    taskMap.get(task)!.add(dep);
                }
            }
        }
    });

    stdin.on('end', () => {
        if (hasCycle) {
            stdout.write('CYCLE\n');
            process.exit(0);
        }

        // Build graph and in-degree count
        const graph: Graph = new Map();
        const inDegree: Map<string, number> = new Map();

        for (const [task, deps] of taskMap) {
            if (!graph.has(task)) {
                graph.set(task, new Set());
            }

            for (const dep of deps) {
                if (!graph.has(dep)) {
                    graph.set(dep, new Set());
                }
                graph.get(dep)!.add(task);
            }

            inDegree.set(task, 0);
        }

        // Calculate in-degree for each node
        for (const [_, neighbors] of graph) {
            for (const neighbor of neighbors) {
                inDegree.set(neighbor, (inDegree.get(neighbor) || 0) + 1);
            }
        }

        // Find all nodes with in-degree 0
        const ready: string[] = [];
        for (const [task, degree] of inDegree) {
            if (degree === 0) {
                ready.push(task);
            }
        }

        // Process nodes in topological order
        const result: string[] = [];
        while (ready.length > 0) {
            // Sort lexicographically
            ready.sort((a, b) => a.localeCompare(b));
            const task = ready.shift()!;
            result.push(task);

            // Decrease in-degree of neighbors
            for (const neighbor of graph.get(task) || []) {
                const newDegree = inDegree.get(neighbor)! - 1;
                inDegree.set(neighbor, newDegree);
                if (newDegree === 0) {
                    ready.push(neighbor);
                }
            }
        }

        // Check for cycle
        if (result.length !== graph.size) {
            stdout.write('CYCLE\n');
        } else {
            stdout.write(result.join('\n') + '\n');
        }

        process.exit(0);
    });

    // Handle errors
    stdin.on('error', () => {
        stdout.write('ERR\n');
        process.exit(0);
    });
}

main();

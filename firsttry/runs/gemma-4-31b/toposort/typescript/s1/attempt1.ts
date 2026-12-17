import * as fs from 'node:fs';
import * as readline from 'node:readline';

/**
 * The goal is to perform a Topological Sort on a directed graph.
 * To handle the requirement "When several tasks are ready, print the lexicographically smallest one first",
 * we use Kahn's algorithm with a Min-Priority Queue (or a sorted array/heap).
 */

async function solve(): Promise<void> {
    const rl = readline.createInterface({
        input: process.stdin,
        terminal: false
    });

    const adj = new Map<string, Set<string>>();
    const inDegree = new Map<string, number>();
    const allNodes = new Set<string>();

    for await (const line of rl) {
        const trimmed = line.trim();
        if (!trimmed) continue;

        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) continue;

        const name = trimmed.substring(0, colonIndex).trim();
        if (!name) continue;

        const depsPart = trimmed.substring(colonIndex + 1).trim();
        const deps = depsPart ? depsPart.split(/\s+/) : [];

        allNodes.add(name);
        if (!adj.has(name)) adj.set(name, new Set());

        for (const dep of deps) {
            if (!dep) continue;
            allNodes.add(dep);
            
            // Edge: dep -> name (name depends on dep)
            if (!adj.has(dep)) adj.set(dep, new Set());
            
            if (!adj.get(dep)!.has(name)) {
                adj.get(dep)!.add(name);
                inDegree.set(name, (inDegree.get(name) || 0) + 1);
            }
        }
    }

    if (allNodes.size === 0) return;

    // Initialize in-degrees for all nodes
    for (const node of allNodes) {
        if (!inDegree.has(node)) {
            inDegree.set(node, 0);
        }
    }

    // Kahn's Algorithm using a sorted list to act as a priority queue
    const queue: string[] = [];
    for (const node of allNodes) {
        if (inDegree.get(node) === 0) {
            queue.push(node);
        }
    }
    queue.sort();

    const result: string[] = [];
    while (queue.length > 0) {
        // Lexicographically smallest first
        const current = queue.shift()!;
        result.push(current);

        const neighbors = adj.get(current);
        if (neighbors) {
            for (const neighbor of neighbors) {
                const newDegree = inDegree.get(neighbor)! - 1;
                inDegree.set(neighbor, newDegree);
                if (newDegree === 0) {
                    queue.push(neighbor);
                    queue.sort();
                }
            }
        }
    }

    if (result.length < allNodes.size) {
        process.stdout.write("CYCLE\n");
    } else {
        process.stdout.write(result.join('\n') + '\n');
    }
}

solve().catch(() => {
    process.exit(0);
});

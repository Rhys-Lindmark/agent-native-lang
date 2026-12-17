import * as fs from 'fs';

type TaskName = string;

function parseInput(input: string): Map<TaskName, Set<TaskName>> {
    const tasks = new Map<TaskName, Set<TaskName>>();

    for (const line of input.split('\n')) {
        const trimmed = line.trim();
        if (trimmed === '') continue;

        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) continue;

        const name = trimmed.substring(0, colonIndex).trim();
        const depsPart = trimmed.substring(colonIndex + 1).trim();

        const deps = depsPart === '' ? new Set<string>() : new Set(depsPart.split(/\s+/).filter(Boolean));

        if (!tasks.has(name)) {
            tasks.set(name, new Set());
        }

        for (const dep of deps) {
            tasks.get(name)!.add(dep);
        }
    }

    return tasks;
}

function topologicalSort(tasks: Map<TaskName, Set<TaskName>>): TaskName[] | null {
    const inDegree = new Map<TaskName, number>();
    const sorted: TaskName[] = [];
    const queue: TaskName[] = [];

    // Initialize all tasks and their dependencies
    for (const [task, deps] of tasks) {
        if (!inDegree.has(task)) {
            inDegree.set(task, 0);
        }
        for (const dep of deps) {
            if (!inDegree.has(dep)) {
                inDegree.set(dep, 0);
            }
        }
    }

    // Calculate in-degree for each node
    for (const [task, deps] of tasks) {
        for (const dep of deps) {
            inDegree.set(dep, inDegree.get(dep)! + 1);
        }
    }

    // Find all nodes with in-degree 0
    for (const [task, degree] of inDegree) {
        if (degree === 0) {
            queue.push(task);
        }
    }

    // Process the queue
    while (queue.length > 0) {
        // Sort lexicographically to get the smallest first
        queue.sort((a, b) => a.localeCompare(b));

        const current = queue.shift()!;
        sorted.push(current);

        // Reduce in-degree for all tasks that depend on current
        for (const [task, deps] of tasks) {
            if (deps.has(current)) {
                inDegree.set(task, inDegree.get(task)! - 1);
                if (inDegree.get(task)! === 0) {
                    queue.push(task);
                }
            }
        }
    }

    // Check for cycles
    if (sorted.length !== inDegree.size) {
        return null;
    }

    return sorted;
}

function main(): void {
    const stdin = fs.readFileSync(0, 'utf-8');
    const tasks = parseInput(stdin);
    const sorted = topologicalSort(tasks);

    if (sorted === null) {
        console.log('CYCLE');
    } else {
        for (const task of sorted) {
            console.log(task);
        }
    }
}

main();

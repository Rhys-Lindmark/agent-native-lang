import * as fs from 'fs';

type TaskName = string;
type TaskMap = Map<TaskName, Set<TaskName>>;
type Dependencies = Map<TaskName, Set<TaskName>>;

function parseInput(input: string): TaskMap {
    const tasks: TaskMap = new Map();

    for (const line of input.split('\n')) {
        const trimmed = line.trim();
        if (trimmed === '') continue;

        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) continue;

        const name = trimmed.substring(0, colonIndex).trim();
        const depsPart = trimmed.substring(colonIndex + 1).trim();

        const deps = new Set(depsPart === '' ? [] : depsPart.split(/\s+/).filter(Boolean));

        if (!tasks.has(name)) {
            tasks.set(name, new Set());
        }

        for (const dep of deps) {
            if (!tasks.has(dep)) {
                tasks.set(dep, new Set());
            }
            tasks.get(name)!.add(dep);
        }
    }

    return tasks;
}

function buildDependencyGraph(tasks: TaskMap): Dependencies {
    const graph: Dependencies = new Map();

    for (const [task, deps] of tasks) {
        if (!graph.has(task)) {
            graph.set(task, new Set());
        }
        for (const dep of deps) {
            if (!graph.has(dep)) {
                graph.set(dep, new Set());
            }
            graph.get(task)!.add(dep);
        }
    }

    return graph;
}

function topologicalSort(graph: Dependencies): TaskName[] | null {
    const inDegree: Map<TaskName, number> = new Map();
    const sorted: TaskName[] = [];
    const queue: TaskName[] = [];

    // Initialize in-degree count
    for (const [task] of graph) {
        inDegree.set(task, 0);
    }

    // Calculate in-degree for each node
    for (const [task, deps] of graph) {
        for (const dep of deps) {
            inDegree.set(dep, (inDegree.get(dep) || 0) + 1);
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

        // Reduce in-degree for all neighbors
        for (const [task, deps] of graph) {
            if (deps.has(current)) {
                const newDegree = inDegree.get(task)! - 1;
                inDegree.set(task, newDegree);
                if (newDegree === 0) {
                    queue.push(task);
                }
            }
        }
    }

    // Check for cycles
    if (sorted.length !== graph.size) {
        return null;
    }

    return sorted;
}

function main(): void {
    const stdin = fs.readFileSync(0, 'utf-8');
    const tasks = parseInput(stdin);
    const graph = buildDependencyGraph(tasks);

    const sorted = topologicalSort(graph);

    if (sorted === null) {
        console.log('CYCLE');
    } else {
        for (const task of sorted) {
            console.log(task);
        }
    }
}

main();

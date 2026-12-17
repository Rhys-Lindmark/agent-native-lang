import * as fs from 'fs';

interface TaskInfo {
    name: string;
    deps: Set<string>;
}

function main(): void {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    // Map to store all tasks and their dependencies
    const tasksMap = new Map<string, TaskInfo>();

    // Helper to get or create a task entry
    function getOrCreateTask(name: string): TaskInfo {
        let task = tasksMap.get(name);
        if (!task) {
            task = { name, deps: new Set() };
            tasksMap.set(name, task);
        }
        return task;
    }

    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '') {
            continue;
        }

        // Parse "name: dep1 dep2 ..."
        const colonIndex = trimmed.indexOf(':');
        if (colonIndex === -1) {
            // Invalid line format? The problem says "lines of the form name: dep1 dep2 ...".
            // If no colon, maybe it's just a name with no deps? Or ignore?
            // Let's assume if there is no colon, it might be an error or we skip.
            // But standard topological sort problems usually have well-formed input.
            // However, "a name may appear on several lines" implies parsing each line.
            // If a line doesn't have a colon, it's not in the specified format.
            // Let's try to parse it as just a name if possible, but safer to skip malformed lines
            // or treat everything before first space as name? No, spec says `name: deps`.
            // I will skip lines without colon as they don't fit the pattern.
            continue;
        }

        const namePart = trimmed.substring(0, colonIndex).trim();
        const depsPart = trimmed.substring(colonIndex + 1).trim();

        if (namePart === '') {
            continue;
        }

        const currentTask = getOrCreateTask(namePart);

        if (depsPart !== '') {
            // Dependencies are tokens separated by whitespace
            const deps = depsPart.split(/\s+/).filter(d => d !== '');
            for (const dep of deps) {
                if (dep === '') continue;
                // Ensure dependency task exists in map
                getOrCreateTask(dep);
                // Add dependency edge: currentTask depends on dep
                currentTask.deps.add(dep);
            }
        }
    }

    // Build reverse adjacency list (who depends on whom) and indegree counts
    // Actually, Kahn's algorithm uses indegrees.
    // Indegree of a node = number of dependencies it has that must complete before it.
    // Wait, standard definition: Edge A -> B means A must come before B.
    // Here, if Task X depends on Y, then Y -> X. So Y must come before X.
    // So edge is Y -> X.
    // Indegree of X is the count of its dependencies (Y's).
    
    const indegree = new Map<string, number>();
    const dependents = new Map<string, string[]>(); // Maps a task to list of tasks that depend on it

    for (const [name, _] of tasksMap) {
        indegree.set(name, 0);
        dependents.set(name, []);
    }

    for (const [name, info] of tasksMap) {
        for (const dep of info.deps) {
            // dep -> name
            // Increase indegree of name
            const currentIndeg = indegree.get(name)!;
            indegree.set(name, currentIndeg + 1);
            
            // Add name to dependents of dep
            const depList = dependents.get(dep)!;
            depList.push(name);
        }
    }

    // Collect nodes with indegree 0
    // We need to pick lexicographically smallest when multiple are ready.
    // Use a priority queue or just sort at each step. Since N is likely small enough, 
    // we can use an array and find min, or sort.
    // Let's use a simple approach: maintain a list of available nodes, pick min.
    
    const available: string[] = [];
    for (const [name, deg] of indegree) {
        if (deg === 0) {
            available.push(name);
        }
    }

    const result: string[] = [];
    let processedCount = 0;
    const totalTasks = tasksMap.size;

    while (available.length > 0) {
        // Sort available to get lexicographically smallest first
        available.sort((a, b) => {
            // Compare by byte value (standard JS string comparison is UTF-16 code units, 
            // which matches byte value for ASCII names consisting of letters/digits/underscore)
            if (a < b) return -1;
            if (a > b) return 1;
            return 0;
        });

        const current = available.shift()!; // Take the smallest
        result.push(current);
        processedCount++;

        // Reduce indegree of dependents
        const depsOfCurrent = dependents.get(current) || [];
        for (const neighbor of depsOfCurrent) {
            const newDeg = indegree.get(neighbor)! - 1;
            indegree.set(neighbor, newDeg);
            if (newDeg === 0) {
                available.push(neighbor);
            }
        }
    }

    if (processedCount !== totalTasks) {
        console.log('CYCLE');
    } else {
        for (const task of result) {
            console.log(task);
        }
    }
}

main();

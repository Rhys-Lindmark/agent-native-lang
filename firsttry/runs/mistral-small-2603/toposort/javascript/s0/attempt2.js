const readline = require('readline');
const { stdin, stdout } = require('process');

const rl = readline.createInterface({
  input: stdin,
  output: stdout,
  terminal: false
});

const lines = [];
rl.on('line', (line) => {
  if (line.trim() === '') return;
  lines.push(line);
});

rl.on('close', () => {
  const tasks = new Map();
  const dependents = new Map();

  // Parse input
  for (const line of lines) {
    const [name, ...deps] = line.split(/[: ]+/).filter(Boolean);
    if (!tasks.has(name)) {
      tasks.set(name, new Set());
    }
    for (const dep of deps) {
      tasks.get(name).add(dep);
      if (!dependents.has(dep)) {
        dependents.set(dep, new Set());
      }
      dependents.get(dep).add(name);
    }
  }

  // Collect all task names (including those that only appear as dependencies)
  const allTasks = new Set(tasks.keys());
  for (const deps of tasks.values()) {
    for (const dep of deps) {
      allTasks.add(dep);
    }
  }

  // Kahn's algorithm for topological sort
  const inDegree = new Map();
  const queue = [];
  const result = [];

  // Initialize inDegree for all tasks
  for (const task of allTasks) {
    inDegree.set(task, 0);
  }

  // Calculate in-degree
  for (const [task, deps] of tasks) {
    for (const dep of deps) {
      inDegree.set(dep, inDegree.get(dep) + 1);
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
    // Sort lexicographically to ensure smallest first
    queue.sort();
    const current = queue.shift();
    result.push(current);

    // Update in-degrees of dependents
    if (dependents.has(current)) {
      for (const dependent of dependents.get(current)) {
        inDegree.set(dependent, inDegree.get(dependent) - 1);
        if (inDegree.get(dependent) === 0) {
          queue.push(dependent);
        }
      }
    }
  }

  // If result doesn't include all tasks, there's a cycle
  if (result.length !== allTasks.size) {
    console.log('CYCLE');
  } else {
    console.log(result.join('\n'));
  }

  process.exit(0);
});

use std::collections::{HashMap, HashSet, VecDeque};
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Map task to its dependencies
    let mut graph: HashMap<String, HashSet<String>> = HashMap::new();
    // Map task to number of dependencies not yet processed
    let mut in_degree: HashMap<String, usize> = HashMap::new();
    // Set of all tasks
    let mut tasks: HashSet<String> = HashSet::new();

    // Parse input
    while let Some(Ok(line)) = lines.next() {
        if line.trim().is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split(':').collect();
        if parts.len() != 2 {
            continue; // Invalid line format
        }

        let task = parts[0].trim().to_string();
        let deps_str = parts[1].trim();
        let deps: Vec<String> = if deps_str.is_empty() {
            Vec::new()
        } else {
            deps_str.split_whitespace().map(|s| s.to_string()).collect()
        };

        tasks.insert(task.clone());
        for dep in &deps {
            tasks.insert(dep.clone());
            graph.entry(dep.clone()).or_default().insert(task.clone());
        }

        // Add the current task to the graph with its dependencies
        graph.entry(task.clone()).or_default().extend(deps);
    }

    // Initialize in_degree for all tasks
    for task in &tasks {
        *in_degree.entry(task.clone()).or_insert(0);
    }

    // Calculate in_degree based on dependencies
    for (task, deps) in &graph {
        if deps.is_empty() {
            continue;
        }
        for dep in deps {
            *in_degree.entry(dep.clone()).or_insert(0) += 1;
        }
    }

    // Kahn's algorithm for topological sort
    let mut queue: VecDeque<String> = VecDeque::new();
    for task in &tasks {
        if in_degree.get(task) == Some(&0) {
            queue.push_back(task.clone());
        }
    }

    let mut queue: VecDeque<String> = VecDeque::new();
    for task in tasks.iter().filter(|t| in_degree.get(*t) == Some(&0)) {
        queue.push_back(task.clone());
    }

    let mut result = Vec::new();
    while let Some(task) = queue.pop_front() {
        result.push(task.clone());

        if let Some(deps) = graph.get(&task) {
            for dep in deps {
                let entry = in_degree.get_mut(dep).unwrap();
                *entry -= 1;
                if *entry == 0 {
                    queue.push_back(dep.clone());
                }
            }
        }
    }

    // Check for cycles
    if result.len() != tasks.len() {
        println!("CYCLE");
    } else {
        // Sort lexicographically when multiple tasks are ready
        let mut result: Vec<String> = result;
        result.sort();
        for task in result {
            println!("{}", task);
        }
    }
}

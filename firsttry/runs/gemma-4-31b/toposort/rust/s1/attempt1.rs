use std::collections::{BTreeMap, BTreeSet};
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let lines = stdin.lock().lines();

    // Map of task -> set of tasks it depends on
    let mut adj: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    // Set of all tasks encountered (either as a key or a dependency)
    let mut all_tasks: BTreeSet<String> = BTreeSet::new();

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        // Split by ':' to separate task name from dependencies
        let parts: Vec<&str> = trimmed.splitn(2, ':').collect();
        if parts.len() == 0 {
            continue;
        }

        let name = parts[0].trim();
        if name.is_empty() {
            continue;
        }

        all_tasks.insert(name.to_string());
        let entry = adj.entry(name.to_string()).or_insert_with(BTreeSet::new);

        if parts.len() > 1 {
            let deps = parts[1].trim();
            for dep in deps.split_whitespace() {
                let dep_str = dep.to_string();
                all_tasks.insert(dep_str.clone());
                entry.insert(dep_str);
            }
        }
    }

    if all_tasks.is_empty() {
        return;
    }

    // Kahn's Algorithm for Topological Sort
    // 1. Calculate in-degrees
    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    for task in &all_tasks {
        in_degree.insert(task.clone(), 0);
    }

    for (task, deps) in &adj {
        for dep in deps {
            // Note: dependency is 'dep', task is 'task'. 
            // Edge is dep -> task.
            let count = in_degree.get_mut(task).unwrap();
            *count += 1;
        }
    }

    // 2. Queue of nodes with 0 in-degree (lexicographically sorted via BTreeSet)
    let mut ready_queue: BTreeSet<String> = BTreeSet::new();
    for (task, &deg) in &in_degree {
        if deg == 0 {
            ready_queue.insert(task.clone());
        }
    }

    let mut result = Vec::new();
    while let Some(current) = ready_queue.pop_first() {
        result.push(current.clone());

        // Find all tasks that depend on the current task
        for (task, deps) in &adj {
            if deps.contains(&current) {
                let deg = in_degree.get_mut(task).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    ready_queue.insert(task.clone());
                }
            }
        }
    }

    if result.len() == all_tasks.len() {
        for task in result {
            println!("{}", task);
        }
    } else {
        println!("CYCLE");
    }
}

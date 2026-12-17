use std::collections::{BTreeMap, BTreeSet};
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let lines = stdin.lock().lines();

    // Map from task name to the set of tasks it depends on
    let mut adj: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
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

        // Split by the first colon
        let parts: Vec<&str> = trimmed.splitn(2, ':').collect();
        if parts.len() < 1 {
            continue;
        }

        let name = parts[0].trim();
        if name.is_empty() {
            continue;
        }

        all_tasks.insert(name.to_string());
        let entry = adj.entry(name.to_string()).or_insert_with(BTreeSet::new);

        if parts.len() == 2 {
            let deps = parts[1].trim();
            for dep in deps.split_whitespace() {
                let dep_name = dep.to_string();
                all_tasks.insert(dep_name.clone());
                entry.insert(dep_name);
            }
        }
    }

    if all_tasks.is_empty() {
        return;
    }

    // To track in-degrees for Kahn's algorithm
    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    // To track who depends on a specific task (reverse graph)
    let mut reverse_adj: BTreeMap<String, Vec<String>> = BTreeMap::new();

    for task in &all_tasks {
        in_degree.entry(task.clone()).or_insert(0);
    }

    for (task, deps) in &adj {
        for dep in deps {
            *in_degree.entry(task.clone()).or_insert(0) += 1;
            reverse_adj.entry(dep.clone()).or_insert_with(Vec::new).push(task.clone());
        }
    }

    // Min-heap (using BTreeSet to simulate a priority queue of ready tasks)
    let mut ready_queue: BTreeSet<String> = BTreeSet::new();
    for (task, &deg) in &in_degree {
        if deg == 0 {
            ready_queue.insert(task.clone());
        }
    }

    let mut result = Vec::new();
    let total_tasks = all_tasks.len();

    while let Some(current) = ready_queue.pop_first() {
        result.push(current.clone());

        if let Some(dependents) = reverse_adj.get(&current) {
            for dep in dependents {
                let deg = in_degree.get_mut(dep).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    ready_queue.insert(dep.clone());
                }
            }
        }
    }

    if result.len() < total_tasks {
        println!("CYCLE");
    } else {
        for task in result {
            println!("{}", task);
        }
    }
}

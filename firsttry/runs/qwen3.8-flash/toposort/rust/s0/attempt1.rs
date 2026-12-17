use std::collections::{HashMap, HashSet, BinaryHeap};
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse input: collect all tasks and their dependencies
    let mut deps_map: HashMap<String, HashSet<String>> = HashMap::new();
    let mut all_tasks: HashSet<String> = HashSet::new();

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        // Split on first colon
        let parts: Vec<&str> = trimmed.splitn(2, ':').collect();
        if parts.len() != 2 {
            continue;
        }

        let name = parts[0].trim().to_string();
        let dep_str = parts[1].trim();

        // Add the task itself
        all_tasks.insert(name.clone());

        // Ensure entry exists in deps_map
        deps_map.entry(name.clone()).or_insert_with(HashSet::new);

        if !dep_str.is_empty() {
            for token in dep_str.split_whitespace() {
                let dep = token.to_string();
                all_tasks.insert(dep.clone());
                deps_map.entry(name.clone()).or_insert_with(HashSet::new).insert(dep);
            }
        }
    }

    if all_tasks.is_empty() {
        return;
    }

    // Build reverse graph (successors) and in-degree counts
    // For topological sort with Kahn's algorithm using a min-heap by lexicographic order
    // We need: for each task, which tasks depend on it (i.e., its successors)
    // And in-degree = number of dependencies that must come before this task

    let mut in_degree: HashMap<String, usize> = HashMap::new();
    let mut successors: HashMap<String, Vec<String>> = HashMap::new();

    for task in &all_tasks {
        in_degree.insert(task.clone(), 0);
        successors.insert(task.clone(), Vec::new());
    }

    for (task, deps) in &deps_map {
        // Each dep -> task edge means task depends on dep
        // So dep has task as successor, and task's in-degree increases by 1 for each unique dep
        for dep in deps {
            successors.entry(dep.clone()).or_insert_with(Vec::new).push(task.clone());
            *in_degree.entry(task.clone()).or_insert(0) += 1;
        }
    }

    // Use a binary heap with reversed ordering to get min-lexicographic first
    // Rust's BinaryHeap is max-heap, so we wrap in Reverse
    use std::cmp::Reverse;
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();

    for task in &all_tasks {
        if in_degree.get(task).copied().unwrap_or(0) == 0 {
            heap.push(Reverse(task.clone()));
        }
    }

    let mut result: Vec<String> = Vec::new();

    while let Some(Reverse(task)) = heap.pop() {
        result.push(task.clone());

        if let Some(succs) = successors.get(&task) {
            for succ in succs {
                let deg = in_degree.get_mut(succ).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    heap.push(Reverse(succ.clone()));
                }
            }
        }
    }

    if result.len() != all_tasks.len() {
        println!("CYCLE");
    } else {
        let stdout = io::stdout();
        let mut writer = stdout.lock();
        for task in &result {
            writeln!(writer, "{}", task).unwrap();
        }
    }
}

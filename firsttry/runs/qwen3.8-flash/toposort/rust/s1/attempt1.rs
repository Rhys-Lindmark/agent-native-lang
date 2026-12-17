use std::collections::{HashMap, HashSet, BinaryHeap};
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse lines: name: dep1 dep2 ...
    // A name may appear on several lines; dependencies are the union.
    // Names that only appear as dependencies are also tasks.
    
    let mut all_tasks: HashSet<String> = HashSet::new();
    // For each task, store its direct dependencies (as a set of strings)
    let mut deps_map: HashMap<String, HashSet<String>> = HashMap::new();
    
    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        
        // Split by ':' to get name and dependency list
        let parts: Vec<&str> = line.splitn(2, ':').collect();
        if parts.len() < 1 {
            continue;
        }
        
        let name = parts[0].trim().to_string();
        if name.is_empty() {
            continue;
        }
        
        all_tasks.insert(name.clone());
        
        let dep_str = if parts.len() > 1 { parts[1].trim() } else { "" };
        
        let entry = deps_map.entry(name.clone()).or_insert_with(HashSet::new);
        
        if !dep_str.is_empty() {
            for token in dep_str.split_whitespace() {
                let dep_name = token.to_string();
                if dep_name.is_empty() {
                    continue;
                }
                all_tasks.insert(dep_name.clone());
                entry.insert(dep_name);
            }
        }
    }
    
    // If no tasks, print nothing
    if all_tasks.is_empty() {
        return;
    }
    
    // Build in-degree map and adjacency list for topological sort
    // We need: for each task, how many dependencies it has (in-degree in the dependency graph where edges go from dep -> dependent)
    // Actually, let's think carefully:
    // Task T depends on D means D must come before T.
    // So edge D -> T. In-degree of T counts how many things T depends on.
    // When we process a node, we reduce in-degree of its dependents.
    
    let mut in_degree: HashMap<String, usize> = HashMap::new();
    let mut dependents: HashMap<String, Vec<String>> = HashMap::new(); // dep -> list of tasks that depend on it
    
    for task in &all_tasks {
        in_degree.insert(task.clone(), 0);
        dependents.insert(task.clone(), Vec::new());
    }
    
    for (task, deps) in &deps_map {
        for dep in deps {
            // dep must come before task
            *in_degree.get_mut(task).unwrap() += 1;
            dependents.get_mut(dep.as_str()).unwrap().push(task.clone());
        }
    }
    
    // Use a min-heap (BinaryHeap with Reverse) for lexicographically smallest first
    let mut heap: BinaryHeap<std::cmp::Reverse<String>> = BinaryHeap::new();
    
    for (task, &deg) in &in_degree {
        if deg == 0 {
            heap.push(std::cmp::Reverse(task.clone()));
        }
    }
    
    let mut result: Vec<String> = Vec::new();
    let mut processed_count = 0;
    
    while let Some(std::cmp::Reverse(node)) = heap.pop() {
        result.push(node.clone());
        processed_count += 1;
        
        if let Some(deps_of_node) = dependents.get(&node) {
            for dependent in deps_of_node {
                let deg = in_degree.get_mut(dependent).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    heap.push(std::cmp::Reverse(dependent.clone()));
                }
            }
        }
    }
    
    if processed_count != all_tasks.len() {
        println!("CYCLE");
    } else {
        let stdout = io::stdout();
        let mut handle = stdout.lock();
        for task in &result {
            writeln!(handle, "{}", task).unwrap();
        }
    }
}

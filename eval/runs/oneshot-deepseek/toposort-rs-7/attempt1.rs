use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::io::{self, Read, Write};
use std::cmp::Reverse;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Map task name -> set of dependencies
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split on first ':'
        if let Some(colon_pos) = line.find(':') {
            let name = line[..colon_pos].trim();
            let rest = &line[colon_pos + 1..];
            let dep_list: Vec<&str> = rest.split_whitespace().collect();
            let entry = deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
            for d in dep_list {
                entry.insert(d.to_string());
                // Ensure dependency appears as a task
                deps.entry(d.to_string()).or_insert_with(BTreeSet::new);
            }
        } else {
            // No colon: treat as task with no deps (though spec says format has colon)
            let name = line.trim();
            if !name.is_empty() {
                deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
            }
        }
    }

    // Compute in-degree: number of dependencies each task has (unresolved)
    // We'll do Kahn's algorithm on dependency graph where edge dep -> task
    // in-degree of task = number of its dependencies (not yet processed)

    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    // reverse adjacency: dep -> set of tasks depending on it
    let mut dependents: BTreeMap<String, Vec<String>> = BTreeMap::new();

    for (task, dep_set) in &deps {
        in_degree.insert(task.clone(), dep_set.len());
        for d in dep_set {
            dependents.entry(d.clone()).or_insert_with(Vec::new).push(task.clone());
        }
    }

    // Ready heap: tasks with in_degree 0, min-heap by name
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (task, &deg) in &in_degree {
        if deg == 0 {
            heap.push(Reverse(task.clone()));
        }
    }

    let mut order: Vec<String> = Vec::new();
    while let Some(Reverse(task)) = heap.pop() {
        order.push(task.clone());
        if let Some(deps_list) = dependents.get(&task) {
            for dependent in deps_list {
                if let Some(deg) = in_degree.get_mut(dependent) {
                    *deg -= 1;
                    if *deg == 0 {
                        heap.push(Reverse(dependent.clone()));
                    }
                }
            }
        }
    }

    let mut out = io::BufWriter::new(io::stdout().lock());
    if order.len() != deps.len() {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for t in &order {
            writeln!(out, "{}", t).unwrap();
        }
    }
}

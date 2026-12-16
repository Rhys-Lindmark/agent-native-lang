use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::io::{self, Read, Write};
use std::cmp::Reverse;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Map: task name -> set of dependencies
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split at first ':'
        if let Some(pos) = line.find(':') {
            let name = line[..pos].trim();
            let rest = line[pos + 1..].trim();
            if name.is_empty() {
                continue;
            }
            let entry = deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
            for dep in rest.split_whitespace() {
                entry.insert(dep.to_string());
                // Ensure dep exists as a task
                deps.entry(dep.to_string()).or_insert_with(BTreeSet::new);
            }
        }
    }

    // Build reverse adjacency: for each task, who depends on it (dependents)
    // and in-degree = number of dependencies.
    let mut dependents: BTreeMap<String, Vec<String>> = BTreeMap::new();
    let mut indegree: BTreeMap<String, usize> = BTreeMap::new();

    for (task, _) in &deps {
        dependents.entry(task.clone()).or_insert_with(Vec::new);
        indegree.entry(task.clone()).or_insert(0);
    }

    for (task, ds) in &deps {
        *indegree.get_mut(task).unwrap() = ds.len();
        for d in ds {
            dependents.get_mut(d).unwrap().push(task.clone());
        }
    }

    // Kahn's algorithm with a min-heap (by name) for ready tasks.
    // Use Reverse for min-heap on String.
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (task, &deg) in &indegree {
        if deg == 0 {
            heap.push(Reverse(task.clone()));
        }
    }

    let mut result: Vec<String> = Vec::new();
    let total = indegree.len();

    while let Some(Reverse(task)) = heap.pop() {
        result.push(task.clone());
        if let Some(deps_list) = dependents.get(&task) {
            for dep in deps_list {
                let d = indegree.get_mut(dep).unwrap();
                *d -= 1;
                if *d == 0 {
                    heap.push(Reverse(dep.clone()));
                }
            }
        }
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    if result.len() != total {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for task in &result {
            writeln!(out, "{}", task).unwrap();
        }
    }
}

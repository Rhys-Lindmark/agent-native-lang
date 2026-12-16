use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::cmp::Reverse;
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Map: task name -> set of dependencies (tasks it depends on)
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split at first ':'
        if let Some(colon) = line.find(':') {
            let name = line[..colon].trim().to_string();
            let rest = &line[colon + 1..];
            let dep_list: Vec<String> = rest
                .split_whitespace()
                .map(|s| s.to_string())
                .collect();
            let entry = deps.entry(name).or_insert_with(BTreeSet::new);
            for d in dep_list {
                entry.insert(d);
            }
        } else {
            // No colon: treat whole line as a name with no deps? The spec says lines
            // are of the form `name: dep1 dep2 ...`. If no colon, treat as name with empty deps.
            let name = line.to_string();
            deps.entry(name).or_insert_with(BTreeSet::new);
        }
    }

    if deps.is_empty() {
        return;
    }

    // Ensure every dependency that only appears as a dependency is also a task.
    let all_deps: Vec<String> = deps
        .values()
        .flat_map(|s| s.iter().cloned())
        .collect();
    for d in all_deps {
        deps.entry(d).or_insert_with(BTreeSet::new);
    }

    // Build reverse graph: for each task, which tasks depend on it (dependents).
    // Also compute in-degree = number of dependencies.
    let mut dependents: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for name in deps.keys() {
        dependents.entry(name.clone()).or_insert_with(Vec::new);
    }

    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    for (name, dset) in &deps {
        in_degree.insert(name.clone(), dset.len());
        for d in dset {
            dependents.entry(d.clone()).or_insert_with(Vec::new).push(name.clone());
        }
    }

    // Kahn's algorithm with a min-heap (by byte value) for lexicographic order.
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (name, &deg) in &in_degree {
        if deg == 0 {
            heap.push(Reverse(name.clone()));
        }
    }

    let mut result: Vec<String> = Vec::new();
    let total = deps.len();

    while let Some(Reverse(name)) = heap.pop() {
        result.push(name.clone());
        if let Some(deps_on_name) = dependents.get(&name) {
            for dependent in deps_on_name {
                let deg = in_degree.get_mut(dependent).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    heap.push(Reverse(dependent.clone()));
                }
            }
        }
    }

    let mut out = io::stdout();
    if result.len() != total {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for name in result {
            writeln!(out, "{}", name).unwrap();
        }
    }
}

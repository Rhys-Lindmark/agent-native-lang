use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::io::{self, Read, Write};
use std::cmp::Reverse;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // deps: task -> set of dependencies
    // reverse: task -> set of tasks depending on it
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    let mut reverse: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split on first ':'
        let (name, rest) = match line.split_once(':') {
            Some((n, r)) => (n.trim(), r),
            None => (line, ""),
        };
        if name.is_empty() {
            continue;
        }
        let name = name.to_string();
        deps.entry(name.clone()).or_default();
        reverse.entry(name.clone()).or_default();

        for dep in rest.split_whitespace() {
            let dep = dep.to_string();
            deps.entry(dep.clone()).or_default();
            reverse.entry(dep.clone()).or_default();
            // name depends on dep
            deps.get_mut(&name).unwrap().insert(dep.clone());
            reverse.get_mut(&dep).unwrap().insert(name.clone());
        }
    }

    // Kahn's algorithm: in-degree = number of remaining dependencies
    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    for (task, ds) in &deps {
        in_degree.insert(task.clone(), ds.len());
    }

    // Ready heap: tasks with zero dependencies, min-heap by name
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (task, &deg) in &in_degree {
        if deg == 0 {
            heap.push(Reverse(task.clone()));
        }
    }

    let mut order: Vec<String> = Vec::new();
    while let Some(Reverse(task)) = heap.pop() {
        order.push(task.clone());
        if let Some(dependents) = reverse.get(&task) {
            for dependent in dependents {
                let d = in_degree.get_mut(dependent).unwrap();
                *d -= 1;
                if *d == 0 {
                    heap.push(Reverse(dependent.clone()));
                }
            }
        }
    }

    let stdout = io::stdout();
    let mut out = stdout.lock();
    if order.len() != in_degree.len() {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for task in &order {
            writeln!(out, "{}", task).unwrap();
        }
    }
}

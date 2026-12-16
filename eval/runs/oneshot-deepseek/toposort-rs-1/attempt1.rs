use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse: map name -> set of dependencies
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split at first ':'
        let (name, rest) = match line.split_once(':') {
            Some((n, r)) => (n.trim(), r),
            None => continue, // malformed line, skip
        };
        if name.is_empty() {
            continue;
        }
        let entry = deps.entry(name.to_string()).or_default();
        for dep in rest.split_whitespace() {
            entry.insert(dep.to_string());
            // Ensure dep exists as a task too
            deps.entry(dep.to_string()).or_default();
        }
    }

    // Kahn's algorithm with reverse edges (dependents) and in-degree = number of deps
    // We want: a task is "ready" when all its dependencies have been output.
    // in_degree[name] = number of unresolved dependencies.
    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    // dependents[dep] = set of tasks that depend on dep
    let mut dependents: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for (name, _) in &deps {
        in_degree.entry(name.clone()).or_insert(0);
    }
    for (name, dset) in &deps {
        *in_degree.get_mut(name).unwrap() = dset.len();
        for dep in dset {
            dependents
                .entry(dep.clone())
                .or_default()
                .insert(name.clone());
        }
    }

    // Min-heap by name (byte order). Rust String Ord is byte order, good.
    // BinaryHeap is max-heap, so wrap in Reverse.
    use std::cmp::Reverse;
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (name, &deg) in &in_degree {
        if deg == 0 {
            heap.push(Reverse(name.clone()));
        }
    }

    let mut result: Vec<String> = Vec::new();
    while let Some(Reverse(name)) = heap.pop() {
        result.push(name.clone());
        if let Some(ds) = dependents.get(&name) {
            for d in ds {
                let e = in_degree.get_mut(d).unwrap();
                *e -= 1;
                if *e == 0 {
                    heap.push(Reverse(d.clone()));
                }
            }
        }
    }

    let mut out = io::stdout().lock();
    if result.len() != in_degree.len() {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for name in &result {
            writeln!(out, "{}", name).unwrap();
        }
    }
}

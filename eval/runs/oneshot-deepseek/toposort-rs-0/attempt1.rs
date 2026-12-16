use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Map from task name to set of dependencies
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split at first ':'
        let (name, rest) = match line.split_once(':') {
            Some(x) => x,
            None => continue,
        };
        let name = name.trim();
        if name.is_empty() {
            continue;
        }
        let entry = deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
        for dep in rest.split_whitespace() {
            let dep = dep.trim();
            if dep.is_empty() {
                continue;
            }
            // Ensure dep appears as a task too
            deps.entry(dep.to_string()).or_insert_with(BTreeSet::new);
            entry.insert(dep.to_string());
        }
    }

    // Build reverse graph: for each task, which tasks depend on it (dependents)
    // and in-degree = number of dependencies.
    let mut dependents: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for name in deps.keys() {
        dependents.entry(name.clone()).or_insert_with(Vec::new);
    }
    for (name, ds) in &deps {
        for d in ds {
            dependents.entry(d.clone()).or_insert_with(Vec::new).push(name.clone());
        }
    }

    // Kahn's algorithm with min-heap on names ready (in-degree 0).
    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    for (name, ds) in &deps {
        in_degree.insert(name.clone(), ds.len());
    }

    // Use BinaryHeap with Reverse to get lexicographically smallest.
    // Since String ordering is by byte value for ASCII; for safety use Vec<u8> compare.
    // Rust String Ord is byte-wise lexicographic, which matches requirement.
    use std::cmp::Reverse;
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (name, &deg) in &in_degree {
        if deg == 0 {
            heap.push(Reverse(name.clone()));
        }
    }

    let mut order: Vec<String> = Vec::new();
    while let Some(Reverse(name)) = heap.pop() {
        order.push(name.clone());
        if let Some(deps_list) = dependents.get(&name) {
            for d in deps_list {
                let cnt = in_degree.get_mut(d).unwrap();
                *cnt -= 1;
                if *cnt == 0 {
                    heap.push(Reverse(d.clone()));
                }
            }
        }
    }

    if order.len() != deps.len() {
        println!("CYCLE");
    } else {
        let mut out = String::new();
        for name in order {
            out.push_str(&name);
            out.push('\n');
        }
        print!("{}", out);
    }
}

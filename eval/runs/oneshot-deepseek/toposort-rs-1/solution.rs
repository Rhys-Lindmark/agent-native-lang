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
        let (name, rest) = match line.split_once(':') {
            Some((n, r)) => (n.trim(), r),
            None => continue,
        };
        if name.is_empty() {
            continue;
        }
        let dep_list: Vec<String> = rest.split_whitespace().map(|s| s.to_string()).collect();
        let entry = deps.entry(name.to_string()).or_default();
        for dep in dep_list {
            entry.insert(dep.clone());
            deps.entry(dep).or_default();
        }
    }

    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    let mut dependents: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for name in deps.keys() {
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

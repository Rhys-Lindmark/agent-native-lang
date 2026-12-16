use std::collections::{BTreeMap, BTreeSet, BinaryHeap};
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let (name_part, dep_part) = match line.split_once(':') {
            Some(x) => x,
            None => continue,
        };
        let name = name_part.trim();
        if name.is_empty() {
            continue;
        }
        // Collect deps first to avoid double mutable borrow
        let mut new_deps: Vec<String> = Vec::new();
        for dep in dep_part.split_whitespace() {
            new_deps.push(dep.to_string());
        }
        let entry = deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
        for d in &new_deps {
            entry.insert(d.clone());
        }
        for d in new_deps {
            deps.entry(d).or_insert_with(BTreeSet::new);
        }
    }

    let mut indegree: BTreeMap<String, usize> = BTreeMap::new();
    let mut dependents: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for name in deps.keys() {
        indegree.insert(name.clone(), 0);
        dependents.entry(name.clone()).or_insert_with(BTreeSet::new);
    }

    for (name, ds) in &deps {
        *indegree.get_mut(name).unwrap() = ds.len();
        for d in ds {
            dependents.entry(d.clone()).or_insert_with(BTreeSet::new).insert(name.clone());
        }
    }

    use std::cmp::Reverse;
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (name, &deg) in &indegree {
        if deg == 0 {
            heap.push(Reverse(name.clone()));
        }
    }

    let mut order: Vec<String> = Vec::new();
    while let Some(Reverse(n)) = heap.pop() {
        order.push(n.clone());
        if let Some(ds) = dependents.get(&n) {
            for d in ds {
                let e = indegree.get_mut(d).unwrap();
                *e -= 1;
                if *e == 0 {
                    heap.push(Reverse(d.clone()));
                }
            }
        }
    }

    let mut out = io::stdout();
    if order.len() != indegree.len() {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for name in order {
            writeln!(out, "{}", name).unwrap();
        }
    }
}

use std::collections::{BTreeMap, BTreeSet, BinaryHeap, VecDeque};
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Map from task name -> set of dependencies
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let (name, rest) = match line.find(':') {
            Some(idx) => (&line[..idx], &line[idx + 1..]),
            None => continue,
        };
        let name = name.trim();
        if name.is_empty() {
            continue;
        }
        let entry = deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
        for dep in rest.split_whitespace() {
            entry.insert(dep.to_string());
            deps.entry(dep.to_string()).or_insert_with(BTreeSet::new);
        }
    }

    // Compute reverse dependencies (dependents) and in-degree = number of dependencies
    let mut dependents: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    for name in deps.keys() {
        dependents.entry(name.clone()).or_insert_with(BTreeSet::new);
    }
    let mut indegree: BTreeMap<String, usize> = BTreeMap::new();
    for (name, ds) in &deps {
        indegree.insert(name.clone(), ds.len());
        for d in ds {
            dependents.entry(d.clone()).or_default().insert(name.clone());
        }
    }

    // Min-heap by name for ready tasks (use Reverse-like behavior)
    // BinaryHeap is max-heap, so we push and pop with custom Ord on a wrapper.
    #[derive(Eq, PartialEq)]
    struct Rev(String);
    impl Ord for Rev {
        fn cmp(&self, other: &Self) -> std::cmp::Ordering {
            other.0.cmp(&self.0)
        }
    }
    impl PartialOrd for Rev {
        fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
            Some(self.cmp(other))
        }
    }

    let mut heap: BinaryHeap<Rev> = BinaryHeap::new();
    for (name, &deg) in &indegree {
        if deg == 0 {
            heap.push(Rev(name.clone()));
        }
    }

    let total = deps.len();
    let mut order: Vec<String> = Vec::with_capacity(total);

    while let Some(Rev(name)) = heap.pop() {
        order.push(name.clone());
        if let Some(ds) = dependents.get(&name) {
            for d in ds {
                let e = indegree.get_mut(d).unwrap();
                *e -= 1;
                if *e == 0 {
                    heap.push(Rev(d.clone()));
                }
            }
        }
    }

    let stdout = io::stdout();
    let mut out = stdout.lock();
    if order.len() != total {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for name in &order {
            writeln!(out, "{}", name).unwrap();
        }
    }
}

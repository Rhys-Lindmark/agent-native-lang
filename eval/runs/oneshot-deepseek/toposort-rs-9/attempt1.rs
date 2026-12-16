use std::collections::{BTreeMap, BTreeSet, BinaryHeap, VecDeque};
use std::io::{self, Read, Write};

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
        let (name_part, rest) = match line.find(':') {
            Some(idx) => (&line[..idx], &line[idx + 1..]),
            None => (line, ""),
        };
        let name = name_part.trim().to_string();
        if name.is_empty() {
            continue;
        }
        let entry = deps.entry(name.clone()).or_insert_with(BTreeSet::new);
        for dep in rest.split_whitespace() {
            entry.insert(dep.to_string());
            deps.entry(dep.to_string()).or_insert_with(BTreeSet::new);
        }
    }

    // Compute in-degree: number of dependencies each task has
    // Build reverse graph: dep -> dependents
    let mut reverse: BTreeMap<String, Vec<String>> = BTreeMap::new();
    for name in deps.keys() {
        reverse.entry(name.clone()).or_insert_with(Vec::new);
    }
    for (name, ds) in &deps {
        for d in ds {
            reverse.entry(d.clone()).or_insert_with(Vec::new).push(name.clone());
        }
    }

    let mut indeg: BTreeMap<String, usize> = BTreeMap::new();
    for (name, ds) in &deps {
        indeg.insert(name.clone(), ds.len());
    }

    // Min-heap by name (lexicographic). Use Reverse via custom ordering:
    // BinaryHeap is max-heap, so we store names and reverse comparison by
    // using a wrapper. Simpler: use a BTreeSet as a sorted ready set.
    let mut ready: BTreeSet<String> = BTreeSet::new();
    for (name, &d) in &indeg {
        if d == 0 {
            ready.insert(name.clone());
        }
    }

    let mut order: Vec<String> = Vec::new();
    while let Some(name) = ready.iter().next().cloned() {
        ready.remove(&name);
        order.push(name.clone());
        if let Some(dependents) = reverse.get(&name) {
            for dep in dependents {
                let e = indeg.get_mut(dep).unwrap();
                *e -= 1;
                if *e == 0 {
                    ready.insert(dep.clone());
                }
            }
        }
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    if order.len() != deps.len() {
        writeln!(out, "CYCLE").unwrap();
    } else {
        for name in &order {
            writeln!(out, "{}", name).unwrap();
        }
    }
}

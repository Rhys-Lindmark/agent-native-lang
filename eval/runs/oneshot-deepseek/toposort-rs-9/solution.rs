use std::collections::{BTreeMap, BTreeSet};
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
        let (name_part, rest) = match line.find(':') {
            Some(idx) => (&line[..idx], &line[idx + 1..]),
            None => (line, ""),
        };
        let name = name_part.trim().to_string();
        if name.is_empty() {
            continue;
        }
        let dep_list: Vec<String> = rest.split_whitespace().map(|s| s.to_string()).collect();
        let entry = deps.entry(name.clone()).or_insert_with(BTreeSet::new);
        for dep in &dep_list {
            entry.insert(dep.clone());
        }
        for dep in dep_list {
            deps.entry(dep).or_insert_with(BTreeSet::new);
        }
    }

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

use std::collections::{HashMap, HashSet};
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut deps: HashMap<String, HashSet<String>> = HashMap::new();
    let mut all_names: HashSet<String> = HashSet::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let (name, rest) = match line.find(':') {
            Some(idx) => (line[..idx].trim(), &line[idx + 1..]),
            None => (line, ""),
        };
        if name.is_empty() {
            continue;
        }
        all_names.insert(name.to_string());
        let entry = deps.entry(name.to_string()).or_insert_with(HashSet::new);
        for dep in rest.split_whitespace() {
            all_names.insert(dep.to_string());
            entry.insert(dep.to_string());
        }
    }

    // Kahn's algorithm with lexicographic selection.
    let mut in_degree: HashMap<String, usize> = HashMap::new();
    let mut children: HashMap<String, Vec<String>> = HashMap::new();
    for name in &all_names {
        in_degree.insert(name.clone(), 0);
        children.insert(name.clone(), Vec::new());
    }
    for (name, ds) in &deps {
        for d in ds {
            in_degree.entry(name.clone()).and_modify(|x| *x += 1);
            children.entry(d.clone()).and_modify(|v| v.push(name.clone()));
        }
    }

    let mut ready: Vec<String> = in_degree
        .iter()
        .filter(|(_, v)| *v == 0)
        .map(|(k, _)| k.clone())
        .collect();
    ready.sort();

    let mut result: Vec<String> = Vec::new();
    while let Some(name) = {
        if ready.is_empty() {
            None
        } else {
            Some(ready.remove(0))
        }
    } {
        result.push(name.clone());
        if let Some(kids) = children.get(&name) {
            for k in kids {
                if let Some(c) = in_degree.get_mut(k) {
                    *c -= 1;
                    if *c == 0 {
                        // insert maintaining sorted order
                        let pos = ready.binary_search(k).unwrap_or_else(|e| e);
                        ready.insert(pos, k.clone());
                    }
                }
            }
        }
    }

    if result.len() != all_names.len() {
        println!("CYCLE");
    } else {
        let mut out = String::new();
        for name in result {
            out.push_str(&name);
            out.push('\n');
        }
        print!("{}", out);
    }
}

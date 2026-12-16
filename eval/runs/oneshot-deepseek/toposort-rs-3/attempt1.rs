use std::collections::{BTreeMap, BTreeSet, BinaryHeap, HashMap, HashSet};
use std::cmp::Reverse;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Map each task name to its set of dependencies.
    let mut deps: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // Split on first ':'
        if let Some(pos) = line.find(':') {
            let name = line[..pos].trim();
            let rest = line[pos + 1..].trim();
            if name.is_empty() {
                continue;
            }
            let entry = deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
            if !rest.is_empty() {
                for dep in rest.split_whitespace() {
                    entry.insert(dep.to_string());
                    // Ensure dependency appears as a task too.
                    deps.entry(dep.to_string()).or_insert_with(BTreeSet::new);
                }
            }
        } else {
            // A line without ':' — treat as a task with no deps? The spec says
            // lines are of form `name: dep1 dep2 ...`. Ignore malformed lines.
            let name = line.trim();
            if !name.is_empty() {
                deps.entry(name.to_string()).or_insert_with(BTreeSet::new);
            }
        }
    }

    if deps.is_empty() {
        return;
    }

    // Build reverse adjacency: for each task, who depends on it.
    // Also compute in-degree = number of dependencies (unresolved).
    let mut dependents: HashMap<String, Vec<String>> = HashMap::new();
    let mut in_degree: HashMap<String, usize> = HashMap::new();

    for (task, dep_set) in &deps {
        in_degree.insert(task.clone(), dep_set.len());
        for dep in dep_set {
            dependents.entry(dep.clone()).or_insert_with(Vec::new).push(task.clone());
        }
    }

    // Kahn's algorithm with a min-heap (lexicographically smallest first).
    let mut heap: BinaryHeap<Reverse<String>> = BinaryHeap::new();
    for (task, &deg) in &in_degree {
        if deg == 0 {
            heap.push(Reverse(task.clone()));
        }
    }

    let mut result: Vec<String> = Vec::new();
    let total = deps.len();

    while let Some(Reverse(task)) = heap.pop() {
        result.push(task.clone());
        if let Some(deps_of) = dependents.get(&task) {
            for dependent in deps_of {
                let deg = in_degree.get_mut(dependent).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    heap.push(Reverse(dependent.clone()));
                }
            }
        }
    }

    if result.len() != total {
        println!("CYCLE");
    } else {
        for task in result {
            println!("{}", task);
        }
    }
}

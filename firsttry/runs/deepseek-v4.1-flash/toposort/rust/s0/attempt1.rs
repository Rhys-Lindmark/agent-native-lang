use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse input
    let mut deps_map: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }

        if let Some(colon_pos) = line.find(':') {
            let name = line[..colon_pos].trim().to_string();
            let deps_part = line[colon_pos + 1..].trim();

            // Ensure the task itself is in the map
            deps_map.entry(name.clone()).or_insert_with(BTreeSet::new);

            // Add dependencies
            if !deps_part.is_empty() {
                for dep in deps_part.split_whitespace() {
                    let dep = dep.to_string();
                    deps_map.get_mut(&name).unwrap().insert(dep.clone());
                    // Ensure dependency is also a task
                    deps_map.entry(dep).or_insert_with(BTreeSet::new);
                }
            }
        }
    }

    // If empty input, print nothing
    if deps_map.is_empty() {
        return;
    }

    // Build reverse dependency map (who depends on whom)
    let mut dependents: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
    for task in deps_map.keys() {
        dependents.entry(task.clone()).or_insert_with(BTreeSet::new);
    }
    for (task, deps) in &deps_map {
        for dep in deps {
            dependents.get_mut(dep).unwrap().insert(task.clone());
        }
    }

    // Calculate in-degree (number of dependencies)
    let mut in_degree: BTreeMap<String, usize> = BTreeMap::new();
    for (task, deps) in &deps_map {
        in_degree.insert(task.clone(), deps.len());
    }

    // Kahn's algorithm with lexicographic ordering
    let mut ready: BTreeSet<String> = BTreeSet::new();
    for (task, &deg) in &in_degree {
        if deg == 0 {
            ready.insert(task.clone());
        }
    }

    let mut result: Vec<String> = Vec::new();
    let mut processed = 0;

    while let Some(task) = ready.iter().next().cloned() {
        ready.remove(&task);
        result.push(task.clone());
        processed += 1;

        if let Some(deps_on_task) = dependents.get(&task) {
            for dependent in deps_on_task {
                let deg = in_degree.get_mut(dependent).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    ready.insert(dependent.clone());
                }
            }
        }
    }

    // Check for cycle
    if processed != deps_map.len() {
        println!("CYCLE");
        return;
    }

    // Output
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for task in result {
        writeln!(out, "{}", task).unwrap();
    }
}

use std::collections::{HashMap, HashSet, VecDeque};
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let mut tasks: HashMap<String, HashSet<String>> = HashMap::new();

    // Build the dependency graph
    while let Some(Ok(line)) = lines.next() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }

        let mut parts = line.splitn(2, ':');
        let name = parts.next().unwrap().trim().to_string();
        if let Some(deps_str) = parts.next() {
            let deps: HashSet<String> = deps_str
                .split_whitespace()
                .map(|s| s.trim().to_string())
                .collect();
            tasks.entry(name.clone()).or_default().extend(deps);
        } else {
            tasks.entry(name).or_default();
        }
    }

    // Collect all unique task names (including those only appearing as dependencies)
    let mut all_tasks: HashSet<String> = HashSet::new();
    for (task, deps) in &tasks {
        all_tasks.insert(task.clone());
        for dep in deps {
            all_tasks.insert(dep.clone());
        }
    }

    // Build reverse dependency graph and in-degree count
    let mut reverse_deps: HashMap<String, HashSet<String>> = HashMap::new();
    let mut in_degree: HashMap<String, usize> = HashMap::new();
    for task in &all_tasks {
        in_degree.entry(task.clone()).or_insert(0);
    }

    for (task, deps) in &tasks {
        for dep in deps {
            reverse_deps.entry(dep.clone()).or_default().insert(task.clone());
            *in_degree.entry(task.clone()).or_insert(0) += 1;
        }
    }

    // Check for cycles using Kahn's algorithm
    let mut queue: VecDeque<String> = VecDeque::new();
    let mut ready_tasks: Vec<String> = Vec::new();
    for task in &all_tasks {
        if in_degree[task] == 0 {
            ready_tasks.push(task.clone());
        }
    }
    ready_tasks.sort(); // Sort lexicographically when multiple tasks are ready

    for task in ready_tasks {
        queue.push_back(task);
    }

    let mut result = Vec::new();
    while let Some(task) = queue.pop_front() {
        result.push(task.clone());

        if let Some(deps) = reverse_deps.get(&task) {
            for dep in deps {
                let count = in_degree.get_mut(dep).unwrap();
                *count -= 1;
                if *count == 0 {
                    queue.push_back(dep.clone());
                }
            }
        }

        // If there are multiple ready tasks, sort them lexicographically
        if queue.len() > 1 {
            let mut temp_queue: Vec<String> = queue.drain(..).collect();
            temp_queue.sort();
            queue.extend(temp_queue);
        }
    }

    // If not all tasks were processed, there's a cycle
    if result.len() != all_tasks.len() {
        println!("CYCLE");
        return;
    }

    for task in result {
        println!("{}", task);
    }
}

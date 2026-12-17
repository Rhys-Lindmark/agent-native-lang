use std::io::{self, Read};
use std::collections::HashMap;

#[derive(Clone)]
struct Task {
    name: String,
    priority: i64,
    eligible_order: u64,
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut tasks: Vec<Task> = Vec::new();
    let mut name_to_index: HashMap<String, usize> = HashMap::new();
    let mut next_eligible_order: u64 = 0;

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let parts: Vec<&str> = trimmed.split(' ').collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "ADD" => {
                if parts.len() < 3 {
                    // Malformed, but spec says always well-formed. Skip or error?
                    // Let's just print ERR to be safe, though spec says well-formed.
                    println!("ERR");
                    continue;
                }
                let name = parts[1];
                let p_str = parts[2];
                let p: i64 = match p_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        println!("ERR");
                        continue;
                    }
                };

                if name_to_index.contains_key(name) {
                    println!("ERR");
                } else {
                    let idx = tasks.len();
                    tasks.push(Task {
                        name: name.to_string(),
                        priority: p,
                        eligible_order: next_eligible_order,
                    });
                    next_eligible_order += 1;
                    name_to_index.insert(name.to_string(), idx);
                    println!("OK");
                }
            }
            "RUN" => {
                if tasks.is_empty() {
                    println!("IDLE");
                } else {
                    // Find the task with highest priority, then earliest eligible_order
                    let mut best_idx = 0;
                    for i in 1..tasks.len() {
                        if tasks[i].priority > tasks[best_idx].priority {
                            best_idx = i;
                        } else if tasks[i].priority == tasks[best_idx].priority {
                            if tasks[i].eligible_order < tasks[best_idx].eligible_order {
                                best_idx = i;
                            }
                        }
                    }
                    let removed_task = tasks.remove(best_idx);
                    // Update indices in name_to_index
                    // The removed task's name is no longer waiting
                    name_to_index.remove(&removed_task.name);
                    
                    // Rebuild index mapping since we shifted elements
                    // This is O(N) per RUN, which could be slow for 20k commands * 20k tasks = 4e8 ops worst case.
                    // But N=20000 total commands, so max tasks at any time <= 20000.
                    // Worst case: 10000 ADDs then 10000 RUNs. Each RUN rebuilds map of size ~5000 avg.
                    // Total work ~ sum_{k=1}^{10000} k = 5e7, acceptable in Rust -O.
                    
                    // Actually, let's optimize: instead of removing from middle and shifting,
                    // we can mark as deleted and compact occasionally, or use a different structure.
                    // But given constraints (20k commands), O(N) removal + O(N) rebuild might be okay.
                    // Let's try a simpler approach: don't maintain name_to_index as direct index into vec.
                    // Instead, when we need to find by name, scan? No, BOOST needs lookup by name.
                    
                    // Alternative: Use a more stable structure. Since names are unique among waiting tasks,
                    // we can keep name_to_index but update it after each modification.
                    
                    // After tasks.remove(best_idx), all indices >= best_idx shift down by 1.
                    // We need to update name_to_index accordingly.
                    // Iterate over remaining tasks and update their indices.
                    for (i, t) in tasks.iter().enumerate() {
                        name_to_index.insert(t.name.clone(), i);
                    }
                    
                    println!("{}", removed_task.name);
                }
            }
            "PEEK" => {
                if tasks.is_empty() {
                    println!("IDLE");
                } else {
                    let mut best_idx = 0;
                    for i in 1..tasks.len() {
                        if tasks[i].priority > tasks[best_idx].priority {
                            best_idx = i;
                        } else if tasks[i].priority == tasks[best_idx].priority {
                            if tasks[i].eligible_order < tasks[best_idx].eligible_order {
                                best_idx = i;
                            }
                        }
                    }
                    println!("{}", tasks[best_idx].name);
                }
            }
            "BOOST" => {
                if parts.len() < 3 {
                    println!("ERR");
                    continue;
                }
                let name = parts[1];
                let d_str = parts[2];
                let d: i64 = match d_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        println!("ERR");
                        continue;
                    }
                };

                if let Some(&idx) = name_to_index.get(name) {
                    tasks[idx].priority += d;
                    tasks[idx].eligible_order = next_eligible_order;
                    next_eligible_order += 1;
                    println!("OK");
                } else {
                    println!("ERR");
                }
            }
            "COUNT" => {
                println!("{}", tasks.len());
            }
            _ => {
                // Unknown command, skip or error? Spec says only these commands.
                // Just do nothing or print nothing? The problem says one line per command.
                // If unknown, maybe ignore? But let's assume only valid commands.
            }
        }
    }
}

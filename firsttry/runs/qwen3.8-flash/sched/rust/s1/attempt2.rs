use std::io::{self, Read};
use std::collections::{HashMap, BinaryHeap};

#[derive(Clone)]
struct TaskInfo {
    priority: i64,
    eligible_time: u64,
}

#[derive(PartialEq, Eq)]
struct HeapItem {
    priority: i64,
    neg_eligible_time: i64, // Use negative so that smaller time becomes larger in max-heap
    name: String,
}

impl Ord for HeapItem {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        // Max-heap: higher priority first.
        // If priorities are equal, we want the one with *earlier* eligible_time to be "larger".
        // Earlier eligible_time means smaller value.
        // So we compare neg_eligible_time: larger neg_eligible_time means smaller original time.
        self.priority.cmp(&other.priority)
            .then(self.neg_eligible_time.cmp(&other.neg_eligible_time))
    }
}

impl PartialOrd for HeapItem {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut output = String::new();
    let mut heap: BinaryHeap<HeapItem> = BinaryHeap::new();
    let mut tasks: HashMap<String, TaskInfo> = HashMap::new();
    let mut counter: u64 = 0;
    let mut valid_count: usize = 0;

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        
        let parts: Vec<&str> = trimmed.split(' ').collect();
        let cmd = parts[0];
        
        match cmd {
            "ADD" => {
                let name = parts[1].to_string();
                let p: i64 = parts[2].parse().unwrap();
                
                if tasks.contains_key(&name) {
                    output.push_str("ERR\n");
                } else {
                    let info = TaskInfo {
                        priority: p,
                        eligible_time: counter,
                    };
                    counter += 1;
                    tasks.insert(name.clone(), info.clone());
                    heap.push(HeapItem {
                        priority: p,
                        neg_eligible_time: -(info.eligible_time as i64),
                        name: name.clone(),
                    });
                    valid_count += 1;
                    output.push_str("OK\n");
                }
            }
            "RUN" => {
                if valid_count == 0 {
                    output.push_str("IDLE\n");
                } else {
                    loop {
                        let item = heap.pop().unwrap();
                        // Check if this item is still valid and matches current state
                        if let Some(current_info) = tasks.get(&item.name) {
                            // Check if priority matches and eligible_time matches (to handle stale entries from previous boosts? 
                            // Actually, when we boost, we insert a new entry. The old entry remains in the heap but is invalid because its eligible_time won't match or priority won't match?
                            // Wait. When we BOOST, we update `tasks` map with new priority and new eligible_time.
                            // The old entry in the heap has old priority and old eligible_time.
                            // So we can check if the popped item's priority and neg_eligible_time match the current task's priority and eligible_time.
                            
                            let expected_neg_time = -(current_info.eligible_time as i64);
                            if item.priority == current_info.priority && item.neg_eligible_time == expected_neg_time {
                                // Valid entry
                                tasks.remove(&item.name);
                                valid_count -= 1;
                                output.push_str(&format!("{}\n", item.name));
                                break;
                            }
                            // Else it's a stale entry, discard and continue popping
                        } else {
                            // Name not in map, stale entry, discard
                        }
                    }
                }
            }
            "PEEK" => {
                if valid_count == 0 {
                    output.push_str("IDLE\n");
                } else {
                    loop {
                        let item = heap.peek().unwrap();
                        if let Some(current_info) = tasks.get(&item.name) {
                            let expected_neg_time = -(current_info.eligible_time as i64);
                            if item.priority == current_info.priority && item.neg_eligible_time == expected_neg_time {
                                output.push_str(&format!("{}\n", item.name));
                                break;
                            }
                        }
                        // Stale entry, need to remove it. But peek doesn't remove.
                        // We must pop it. But then we lose it if it was the only one? No, if it's stale, we don't care.
                        // However, if we pop, we modify the heap. This is fine for PEEK as long as we eventually find a valid one or empty.
                        // But wait, if we pop a stale entry during PEEK, it's gone forever. That's correct because it's invalid.
                        heap.pop();
                        if heap.is_empty() {
                            // Should not happen if valid_count > 0, but just in case
                            output.push_str("IDLE\n");
                            break;
                        }
                    }
                }
            }
            "BOOST" => {
                let name = parts[1].to_string();
                let d: i64 = parts[2].parse().unwrap();
                
                if let Some(info) = tasks.get_mut(&name) {
                    info.priority += d;
                    info.eligible_time = counter;
                    counter += 1;
                    
                    heap.push(HeapItem {
                        priority: info.priority,
                        neg_eligible_time: -(info.eligible_time as i64),
                        name: name.clone(),
                    });
                    output.push_str("OK\n");
                } else {
                    output.push_str("ERR\n");
                }
            }
            "COUNT" => {
                output.push_str(&format!("{}\n", valid_count));
            }
            _ => {}
        }
    }

    print!("{}", output);
}

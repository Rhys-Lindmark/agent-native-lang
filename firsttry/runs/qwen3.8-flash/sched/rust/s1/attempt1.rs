use std::io::{self, Read, Write};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut output = String::new();
    // Priority queue: (priority, -eligible_time) so that highest priority comes first,
    // and among equal priorities, the one with smallest eligible_time (earliest) comes first.
    // We use a max-heap via BinaryHeap which is a max-heap by default.
    // Tuple ordering: first compares priority (higher is better), then compares -eligible_time 
    // (which means smaller eligible_time gives larger -eligible_time? No.)
    // Let's think carefully.
    // We want: higher priority wins. If tie, earlier eligible time wins.
    // BinaryHeap is a max-heap. So we want the "largest" element to be popped first.
    // Element: (priority, key_for_tie_breaker)
    // For priority: larger is better -> use priority directly.
    // For tie-breaker: we want earlier eligible time to win. Earlier time = smaller timestamp.
    // But max-heap picks largest. So if we store (-timestamp), then larger -timestamp means smaller timestamp.
    // Wait: if t1 < t2 (t1 is earlier), then -t1 > -t2. So storing -timestamp works for max-heap.
    // So tuple: (priority, -timestamp). Max-heap will pick highest priority, and among ties, highest -timestamp (= earliest time).
    
    let mut heap: std::collections::BinaryHeap<(i64, i64)> = std::collections::BinaryHeap::new();
    let mut name_map: HashMap<String, TaskInfo> = HashMap::new();
    let mut counter: u64 = 0;
    let mut valid_count: usize = 0;

    struct TaskInfo {
        priority: i64,
        eligible_time: u64,
    }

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
                
                if name_map.contains_key(&name) {
                    output.push_str("ERR\n");
                } else {
                    let info = TaskInfo {
                        priority: p,
                        eligible_time: counter,
                    };
                    counter += 1;
                    name_map.insert(name.clone(), info);
                    heap.push((p, -(info.eligible_time as i64)));
                    valid_count += 1;
                    output.push_str("OK\n");
                }
            }
            "RUN" => {
                if valid_count == 0 {
                    output.push_str("IDLE\n");
                } else {
                    // Pop until we find a valid entry
                    loop {
                        let (p, neg_t) = heap.pop().unwrap();
                        let t = (-neg_t) as u64;
                        // Find which name has this (p, t)? That's inefficient.
                        // Better approach: when popping, check if the entry is still valid.
                        // We need to know the name associated with the heap entry.
                        // Let's restructure: store (priority, -eligible_time, name) in heap.
                        // But names are strings, cloning them repeatedly might be slow but acceptable for 20000 commands.
                        break; // placeholder
                    }
                    // Redo: store name in heap
                    unreachable!()
                }
            }
            _ => {}
        }
    }
    
    // The above RUN logic was flawed because I didn't store the name in the heap.
    // Let me rewrite properly.
}

use std::io::{self, BufRead};
use std::collections::HashMap;

/// The scheduler needs to track tasks by name (for BOOST) and by priority (for RUN/PEEK).
/// To handle the "earliest eligible" rule for ties, we use a global counter `sequence`.
/// When a task is ADDed or BOOSTed, it gets a new sequence number.
/// Higher priority wins; if priorities are equal, the lower sequence number wins.
struct Task {
    name: String,
    priority: i64,
    sequence: u64,
}

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();
    
    // map: name -> (priority, sequence)
    let mut tasks: HashMap<String, (i64, u64)> = HashMap::new();
    // heap: stores (priority, -sequence, name) to simulate a Max-Heap.
    // Since Rust's BinaryHeap is a Max-Heap, we store priority as is, 
    // but we need the SMALLEST sequence for ties. 
    // To make the smallest sequence "larger" in a Max-Heap, we store it as (u64::MAX - sequence).
    let mut heap = std::collections::BinaryHeap::new();
    
    let mut sequence_counter: u64 = 0;
    let mut active_count: usize = 0;

    for line in reader.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "ADD" => {
                if parts.len() < 3 { continue; }
                let name = parts[1].to_string();
                let priority: i64 = parts[2].parse().unwrap();
                
                if tasks.contains_key(&name) {
                    println!("ERR");
                } else {
                    let seq = sequence_counter;
                    sequence_counter += 1;
                    tasks.insert(name.clone(), (priority, seq));
                    heap.push((priority, std::u64::MAX - seq, name));
                    active_count += 1;
                    println!("OK");
                }
            }
            "RUN" => {
                let mut found = false;
                while let Some((p, neg_seq, name)) = heap.pop() {
                    let seq = std::u64::MAX - neg_seq;
                    // Check if this entry is still valid (not outdated by a BOOST)
                    if let Some(&(current_p, current_seq)) = tasks.get(&name) {
                        if current_p == p && current_seq == seq {
                            println!("{}", name);
                            tasks.remove(&name);
                            active_count -= 1;
                            found = true;
                            break;
                        }
                    }
                }
                if !found {
                    println!("IDLE");
                }
            }
            "PEEK" => {
                let mut found = false;
                // We peek by cloning the heap's top or iterating until a valid entry is found
                // Since we can't easily "peek" and discard invalid entries without popping,
                // we pop until we find a valid one, then push it back.
                let mut temp_storage = Vec::new();
                while let Some(item) = heap.pop() {
                    let (p, neg_seq, ref name) = item;
                    let seq = std::u64::MAX - neg_seq;
                    if let Some(&(current_p, current_seq)) = tasks.get(name) {
                        if current_p == p && current_seq == seq {
                            println!("{}", name);
                            heap.push(item);
                            found = true;
                            break;
                        }
                    }
                    temp_storage.push(item);
                }
                for item in temp_storage {
                    heap.push(item);
                }
                if !found {
                    println!("IDLE");
                }
            }
            "BOOST" => {
                if parts.len() < 3 { continue; }
                let name = parts[1];
                let d: i64 = parts[2].parse().unwrap();
                
                if let Some(val) = tasks.get_mut(name) {
                    val.0 += d; // update priority
                    let new_seq = sequence_counter;
                    sequence_counter += 1;
                    val.1 = new_seq; // update sequence for tie-breaking
                    
                    // Push the updated version to the heap (Lazy removal)
                    heap.push((val.0, std::u64::MAX - new_seq, name.to_string()));
                    println!("OK");
                } else {
                    println!("ERR");
                }
            }
            "COUNT" => {
                println!("{}", active_count);
            }
            _ => {}
        }
    }
}

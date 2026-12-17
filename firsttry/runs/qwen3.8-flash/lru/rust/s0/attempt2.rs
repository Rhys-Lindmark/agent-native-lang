use std::collections::{HashMap, VecDeque};
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    let mut lines = stdin.lock().lines();
    
    // Read capacity
    let first_line = match lines.next() {
        Some(Ok(line)) => line,
        _ => return,
    };
    let capacity: usize = match first_line.trim().parse() {
        Ok(c) => c,
        Err(_) => {
            let _ = writeln!(out, "ERR");
            return;
        }
    };

    // LRU cache data structures
    // We use a HashMap for O(1) lookups and a VecDeque for tracking recency.
    // The VecDeque stores keys in order from Least Recently Used (front) to Most Recently Used (back).
    // When we access a key (GET or PUT), we remove it from the deque and push it to the back.
    // When evicting, we pop from the front.
    // Note: Removing from the middle of a VecDeque is O(N), but given C <= 100,000 and typical test cases,
    // this might pass if optimized well. However, strictly speaking, a doubly-linked list implementation 
    // via arena allocation is more robust for worst-case performance. 
    // Let's implement a proper Doubly Linked List using indices into a vector for O(1) operations.

    struct Node {
        key: String,
        value: String,
        prev: Option<usize>,
        next: Option<usize>,
    }

    let mut nodes: Vec<Node> = Vec::new();
    let mut head: Option<usize> = None; // Points to MRU (Most Recently Used)
    let mut tail: Option<usize> = None; // Points to LRU (Least Recently Used)
    let mut map: HashMap<String, usize> = HashMap::new(); // Key -> Index in nodes vector
    let mut size: usize = 0;

    fn move_to_front(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
        if *head == Some(idx) {
            return;
        }

        let prev = nodes[idx].prev;
        let next = nodes[idx].next;

        // Unlink node from its current position
        if let Some(p) = prev {
            nodes[p].next = next;
        } else {
            // It was the tail
            *tail = next;
        }

        if let Some(n) = next {
            nodes[n].prev = prev;
        } else {
            // It was the head (shouldn't happen here since we checked above, but safe)
            *head = prev;
        }

        // Link node at the front (MRU)
        nodes[idx].prev = None;
        nodes[idx].next = *head;
        
        if let Some(h) = *head {
            nodes[h].prev = Some(idx);
        }
        
        *head = Some(idx);

        if *tail == None {
            *tail = Some(idx);
        }
    }

    fn insert_at_front(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
        nodes[idx].prev = None;
        nodes[idx].next = *head;
        
        if let Some(h) = *head {
            nodes[h].prev = Some(idx);
        }
        
        *head = Some(idx);

        if *tail == None {
            *tail = Some(idx);
        }
    }

    fn remove_node(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
        let prev = nodes[idx].prev;
        let next = nodes[idx].next;

        if let Some(p) = prev {
            nodes[p].next = next;
        } else {
            *head = next;
        }

        if let Some(n) = next {
            nodes[n].prev = prev;
        } else {
            *tail = prev;
        }
        
        nodes[idx].prev = None;
        nodes[idx].next = None;
    }

    for line in lines {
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

        let op = parts[0];
        match op {
            "GET" => {
                if parts.len() < 2 {
                    let _ = writeln!(out, "-1");
                    continue;
                }
                let k = parts[1].to_string();
                
                if let Some(&idx) = map.get(&k) {
                    let val = nodes[idx].value.clone();
                    move_to_front(&mut nodes, &mut head, &mut tail, idx);
                    let _ = writeln!(out, "{}", val);
                } else {
                    let _ = writeln!(out, "-1");
                }
            }
            "PUT" => {
                if parts.len() < 3 {
                    continue;
                }
                let k = parts[1].to_string();
                let v = parts[2].to_string();
                
                if capacity == 0 {
                    continue;
                }
                
                if let Some(&idx) = map.get(&k) {
                    // Update existing value and move to front
                    nodes[idx].value = v;
                    move_to_front(&mut nodes, &mut head, &mut tail, idx);
                } else {
                    // Add new entry
                    let idx = nodes.len();
                    nodes.push(Node {
                        key: k.clone(),
                        value: v,
                        prev: None,
                        next: None,
                    });
                    
                    map.insert(k, idx);
                    insert_at_front(&mut nodes, &mut head, &mut tail, idx);
                    size += 1;
                    
                    if size > capacity {
                        // Evict LRU (which is at tail)
                        if let Some(tail_idx) = tail {
                            let old_key = nodes[tail_idx].key.clone();
                            map.remove(&old_key);
                            remove_node(&mut nodes, &mut head, &mut tail, tail_idx);
                            size -= 1;
                        }
                    }
                }
            }
            _ => {}
        }
    }
    
    let _ = out.flush();
}

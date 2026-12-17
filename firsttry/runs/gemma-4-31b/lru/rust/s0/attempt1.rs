use std::collections::HashMap;
use std::io::{self, BufRead};

/// A simple Doubly Linked List node to track usage order.
struct Node {
    key: String,
    prev: Option<usize>,
    next: Option<usize>,
}

struct LRUCache {
    capacity: usize,
    map: HashMap<String, (String, usize)>, // key -> (value, node_index)
    nodes: Vec<Node>,                     // Pool of nodes to avoid complex pointer logic
    head: Option<usize>,                  // Most Recently Used
    tail: Option<usize>,                  // Least Recently Used
    free_indices: Vec<usize>,             // Recycled slots in the nodes vector
}

impl LRUCache {
    fn new(capacity: usize) -> Self {
        Self {
            capacity,
            map: HashMap::new(),
            nodes: Vec::new(),
            head: None,
            tail: None,
            free_indices: Vec::new(),
        }
    }

    fn detach(&mut self, idx: usize) {
        let prev = self.nodes[idx].prev;
        let next = self.nodes[idx].next;

        if let Some(p) = prev {
            self.nodes[p].next = next;
        } else {
            self.head = next;
        }

        if let Some(n) = next {
            self.nodes[n].prev = prev;
        } else {
            self.tail = prev;
        }
    }

    fn attach_front(&mut self, idx: usize) {
        self.nodes[idx].prev = None;
        self.nodes[idx].next = self.head;

        if let Some(h) = self.head {
            self.nodes[h].prev = Some(idx);
        } else {
            self.tail = Some(idx);
        }
        self.head = Some(idx);
    }

    fn get(&mut self, key: &str) -> Option<String> {
        if self.capacity == 0 { return None; }
        if let Some(&(ref val, idx)) = self.map.get(key) {
            let val_clone = val.clone();
            let idx_val = idx;
            self.detach(idx_val);
            self.attach_front(idx_val);
            Some(val_clone)
        } else {
            None
        }
    }

    fn put(&mut self, key: String, value: String) {
        if self.capacity == 0 { return; }

        if let Some(&(ref _old_val, idx)) = self.map.get(&key) {
            // Update existing
            let idx_val = idx;
            self.map.insert(key, (value, idx_val));
            self.detach(idx_val);
            self.attach_front(idx_val);
        } else {
            // Insert new
            if self.map.len() >= self.capacity {
                // Evict LRU (tail)
                if let Some(t_idx) = self.tail {
                    let t_key = self.nodes[t_idx].key.clone();
                    self.map.remove(&t_key);
                    self.detach(t_idx);
                    self.free_indices.push(t_idx);
                }
            }

            let idx = if let Some(recycled) = self.free_indices.pop() {
                self.nodes[recycled] = Node { key: key.clone(), prev: None, next: None };
                recycled
            } else {
                let new_idx = self.nodes.len();
                self.nodes.push(Node { key: key.clone(), prev: None, next: None });
                new_idx
            };

            self.map.insert(key, (value, idx));
            self.attach_front(idx);
        }
    }
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Read capacity
    let capacity: usize = match lines.next() {
        Some(Ok(line)) => line.trim().parse().unwrap_or(0),
        _ => return,
    };

    let mut cache = LRUCache::new(capacity);

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() { continue; }

        match parts[0] {
            "GET" => {
                if parts.len() >= 2 {
                    match cache.get(parts[1]) {
                        Some(v) => println!("{}", v),
                        None => println!("-1"),
                    }
                }
            }
            "PUT" => {
                if parts.len() >= 3 {
                    cache.put(parts[1].to_string(), parts[2].to_string());
                }
            }
            _ => {}
        }
    }
}

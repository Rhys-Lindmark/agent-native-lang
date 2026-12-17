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
    // HashMap from key to (value, position in recency queue)
    // We use a different approach: maintain a doubly-linked list via indices or use a simpler approach.
    // Since we need O(1) operations and Rust doesn't have built-in linked lists easily accessible for this pattern,
    // we can use a HashMap with values that include a "last accessed" counter, but eviction requires finding min.
    // That would be O(n). With C up to 100000, O(n) per operation might be too slow if many operations.
    
    // Better approach: Use a HashMap<String, String> for storage and a VecDeque<String> for recency order?
    // But removing from middle of VecDeque is O(n).
    
    // Optimal approach: Implement a simple LRU using HashMap + Doubly Linked List simulated with indices.
    // Or: Use a HashMap where each entry stores the value and we also maintain a global timestamp.
    // For eviction, we'd need to find the minimum timestamp among all keys - O(n).
    
    // Let's think about constraints: C <= 100000. If there are many GET/PUT operations, O(C) per PUT could be 
    // 100000 * number_of_operations which might be too slow.
    
    // The standard efficient LRU uses a hash map + doubly linked list. In Rust without external crates, 
    // implementing a custom doubly linked list with arena allocation is possible but complex.
    
    // Alternative: Since we're dealing with strings as keys, let's try a different strategy.
    // We can keep a HashMap<String, (String, u64)> where u64 is an access counter.
    // For eviction, when size > capacity, we need to remove the entry with smallest counter.
    // This makes eviction O(size) which is bad.
    
    // Actually, let me reconsider. For competitive programming style problems with these constraints,
    // sometimes a simpler approach passes if test cases aren't worst-case. But let's do it properly.
    
    // Let's implement a proper LRU with a doubly-linked list using vectors as an arena.
    // Each node has: key, value, prev_idx, next_idx
    
    struct Node {
        key: String,
        value: String,
        prev: Option<usize>,
        next: Option<usize>,
        active: bool,
    }
    
    let mut nodes: Vec<Node> = Vec::new();
    let mut head: Option<usize> = None; // Most recently used
    let mut tail: Option<usize> = None; // Least recently used
    let mut key_to_idx: HashMap<String, usize> = HashMap::new();
    let mut size: usize = 0;
    
    fn add_node(nodes: &mut Vec<Node>, key: String, value: String) -> usize {
        let idx = nodes.len();
        nodes.push(Node {
            key,
            value,
            prev: None,
            next: None,
            active: true,
        });
        idx
    }
    
    fn move_to_front(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
        if *head == Some(idx) {
            return;
        }
        
        // Remove node from its current position
        let prev = nodes[idx].prev;
        let next = nodes[idx].next;
        
        if let Some(p) = prev {
            nodes[p].next = next;
        } else {
            // idx was tail
            *tail = next;
        }
        
        if let Some(n) = next {
            nodes[n].prev = prev;
        } else {
            // idx was head
            *head = prev;
        }
        
        // Insert at front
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
    
    fn evict_lru(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, key_to_idx: &mut HashMap<String, usize>) {
        if let Some(t) = *tail {
            let key = nodes[t].key.clone();
            key_to_idx.remove(&key);
            
            let prev = nodes[t].prev;
            if let Some(p) = prev {
                nodes[p].next = None;
                *tail = Some(p);
            } else {
                *tail = None;
                *head = None;
            }
            nodes[t].active = false;
        }
    }
    
    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let parts: Vec<&str> = line.split_whitespace().collect();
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
                
                if let Some(&idx) = key_to_idx.get(&k) {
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
                
                if let Some(&idx) = key_to_idx.get(&k) {
                    // Update existing
                    nodes[idx].value = v;
                    move_to_front(&mut nodes, &mut head, &mut tail, idx);
                } else {
                    // Add new
                    let idx = add_node(&mut nodes, k.clone(), v);
                    key_to_idx.insert(k, idx);
                    
                    // Insert at front
                    nodes[idx].prev = None;
                    nodes[idx].next = head;
                    if let Some(h) = head {
                        nodes[h].prev = Some(idx);
                    }
                    head = Some(idx);
                    if tail == None {
                        tail = Some(idx);
                    }
                    
                    size += 1;
                    
                    if size > capacity {
                        evict_lru(&mut nodes, &mut head, &mut tail, &mut key_to_idx);
                        size -= 1;
                    }
                }
            }
            _ => {}
        }
    }
    
    let _ = out.flush();
}

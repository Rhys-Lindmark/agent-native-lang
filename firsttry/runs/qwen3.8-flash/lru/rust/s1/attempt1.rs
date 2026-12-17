use std::collections::{HashMap, VecDeque};
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut lines = stdin.lock().lines();
    
    // Read capacity
    let cap_line = match lines.next() {
        Some(Ok(l)) => l,
        _ => return,
    };
    let capacity: usize = match cap_line.trim().parse() {
        Ok(c) => c,
        Err(_) => {
            writeln!(out, "ERR").ok();
            out.flush().ok();
            return;
        }
    };

    if capacity == 0 {
        // Nothing is ever stored. GET always returns -1, PUT does nothing.
        for line in lines {
            let line = match line {
                Ok(l) => l,
                Err(_) => break,
            };
            let parts: Vec<&str> = line.split_whitespace().collect();
            if parts.len() < 2 {
                continue;
            }
            match parts[0] {
                "GET" => {
                    writeln!(out, "-1").ok();
                }
                "PUT" => {
                    // Do nothing
                }
                _ => {}
            }
        }
        out.flush().ok();
        return;
    }

    // LRU Cache implementation using HashMap and a doubly-linked list simulated via indices
    // But since we can't use crates, we'll use HashMap + VecDeque or similar.
    // Actually, for efficiency with up to 100k operations, we need O(1) per operation.
    // We can use HashMap<String, (String, usize)> where usize is an index into a linked-list-like structure.
    // Or simpler: HashMap<String, String> for values, and maintain order separately.
    
    // Let's use a more straightforward approach with HashMap and a VecDeque of keys for ordering,
    // but removing from middle of VecDeque is O(n). That might be too slow for 100k ops.
    
    // Better: Use HashMap<String, Entry> where Entry contains value and prev/next pointers as indices.
    // We'll maintain a free list or just use indices into vectors.
    
    struct Node {
        key: String,
        value: String,
        prev: Option<usize>,
        next: Option<usize>,
    }
    
    let mut nodes: Vec<Node> = Vec::with_capacity(capacity);
    let mut map: HashMap<String, usize> = HashMap::with_capacity(capacity);
    let mut head: Option<usize> = None; // Most recently used
    let mut tail: Option<usize> = None; // Least recently used
    let mut free_list: Vec<usize> = Vec::new();
    
    fn add_to_front(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
        nodes[idx].prev = None;
        nodes[idx].next = *head;
        
        if let Some(h) = *head {
            nodes[h].prev = Some(idx);
        } else {
            *tail = Some(idx);
        }
        *head = Some(idx);
    }
    
    fn remove_from_list(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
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
    
    fn move_to_front(nodes: &mut Vec<Node>, head: &mut Option<usize>, tail: &mut Option<usize>, idx: usize) {
        if *head == Some(idx) {
            return;
        }
        remove_from_list(nodes, head, tail, idx);
        add_to_front(nodes, head, tail, idx);
    }
    
    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() < 2 {
            continue;
        }
        
        match parts[0] {
            "GET" => {
                let k = parts[1];
                if let Some(&idx) = map.get(k) {
                    move_to_front(&mut nodes, &mut head, &mut tail, idx);
                    writeln!(out, "{}", nodes[idx].value).ok();
                } else {
                    writeln!(out, "-1").ok();
                }
            }
            "PUT" => {
                if parts.len() < 3 {
                    continue;
                }
                let k = parts[1];
                let v = parts[2];
                
                if let Some(&idx) = map.get(k) {
                    // Update existing
                    nodes[idx].value = v.to_string();
                    move_to_front(&mut nodes, &mut head, &mut tail, idx);
                } else {
                    // Insert new
                    if map.len() >= capacity {
                        // Evict least recently used (tail)
                        if let Some(tail_idx) = tail {
                            let old_key = nodes[tail_idx].key.clone();
                            remove_from_list(&mut nodes, &mut head, &mut tail, tail_idx);
                            map.remove(&old_key);
                            free_list.push(tail_idx);
                        }
                    }
                    
                    let new_idx = if let Some(free_idx) = free_list.pop() {
                        free_idx
                    } else {
                        let idx = nodes.len();
                        nodes.push(Node {
                            key: String::new(),
                            value: String::new(),
                            prev: None,
                            next: None,
                        });
                        idx
                    };
                    
                    nodes[new_idx].key = k.to_string();
                    nodes[new_idx].value = v.to_string();
                    add_to_front(&mut nodes, &mut head, &mut tail, new_idx);
                    map.insert(k.to_string(), new_idx);
                }
            }
            _ => {}
        }
    }
    
    out.flush().ok();
}

use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    
    let capacity: usize = match lines.next() {
        Some(Ok(line)) => line.trim().parse().unwrap_or(0),
        _ => 0,
    };
    
    // We implement LRU using a HashMap for O(1) lookup and a doubly-linked list
    // maintained via indices in a Vec-based arena for O(1) operations.
    // Each node stores: key, value, prev index, next index.
    // We use usize sentinel values with Option to represent null pointers.
    
    struct Node {
        key: String,
        value: String,
        prev: Option<usize>,
        next: Option<usize>,
    }
    
    struct LruCache {
        capacity: usize,
        map: HashMap<String, usize>, // key -> node index
        nodes: Vec<Option<Node>>,     // arena; None means slot is free
        free_list: Vec<usize>,        // reusable slots
        head: Option<usize>,          // most recently used
        tail: Option<usize>,          // least recently used
        len: usize,
    }
    
    impl LruCache {
        fn new(capacity: usize) -> Self {
            LruCache {
                capacity,
                map: HashMap::new(),
                nodes: Vec::new(),
                free_list: Vec::new(),
                head: None,
                tail: None,
                len: 0,
            }
        }
        
        fn alloc_node(&mut self, key: String, value: String) -> usize {
            let node = Node {
                key,
                value,
                prev: None,
                next: None,
            };
            if let Some(idx) = self.free_list.pop() {
                self.nodes[idx] = Some(node);
                idx
            } else {
                self.nodes.push(Some(node));
                self.nodes.len() - 1
            }
        }
        
        fn free_node(&mut self, idx: usize) {
            self.nodes[idx] = None;
            self.free_list.push(idx);
        }
        
        fn unlink(&mut self, idx: usize) {
            let (prev, next) = {
                let node = self.nodes[idx].as_ref().unwrap();
                (node.prev, node.next)
            };
            match prev {
                Some(p) => self.nodes[p].as_mut().unwrap().next = next,
                None => self.head = next,
            }
            match next {
                Some(n) => self.nodes[n].as_mut().unwrap().prev = prev,
                None => self.tail = prev,
            }
        }
        
        fn push_front(&mut self, idx: usize) {
            {
                let node = self.nodes[idx].as_mut().unwrap();
                node.prev = None;
                node.next = self.head;
            }
            match self.head {
                Some(h) => {
                    self.nodes[h].as_mut().unwrap().prev = Some(idx);
                }
                None => {
                    self.tail = Some(idx);
                }
            }
            self.head = Some(idx);
        }
        
        fn move_to_front(&mut self, idx: usize) {
            if self.head == Some(idx) {
                return;
            }
            self.unlink(idx);
            self.push_front(idx);
        }
        
        fn get(&mut self, key: &str) -> Option<String> {
            if let Some(&idx) = self.map.get(key) {
                let value = self.nodes[idx].as_ref().unwrap().value.clone();
                self.move_to_front(idx);
                Some(value)
            } else {
                None
            }
        }
        
        fn put(&mut self, key: String, value: String) {
            if self.capacity == 0 {
                return;
            }
            if let Some(&idx) = self.map.get(&key) {
                // Update existing
                self.nodes[idx].as_mut().unwrap().value = value;
                self.move_to_front(idx);
                return;
            }
            // Insert new
            if self.len >= self.capacity {
                // Evict LRU (tail)
                if let Some(t) = self.tail {
                    self.unlink(t);
                    let old_key = self.nodes[t].as_ref().unwrap().key.clone();
                    self.map.remove(&old_key);
                    self.free_node(t);
                    self.len -= 1;
                }
            }
            let idx = self.alloc_node(key.clone(), value);
            self.map.insert(key, idx);
            self.push_front(idx);
            self.len += 1;
        }
    }
    
    let mut cache = LruCache::new(capacity);
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    
    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut parts = line.split_whitespace();
        match parts.next() {
            Some("GET") => {
                if let Some(k) = parts.next() {
                    match cache.get(k) {
                        Some(v) => {
                            let _ = writeln!(out, "{}", v);
                        }
                        None => {
                            let _ = writeln!(out, "-1");
                        }
                    }
                }
            }
            Some("PUT") => {
                if let (Some(k), Some(v)) = (parts.next(), parts.next()) {
                    cache.put(k.to_string(), v.to_string());
                }
            }
            _ => {}
        }
    }
}

use std::collections::HashMap;
use std::io::{self, BufRead, Write};

struct Node {
    key: String,
    value: String,
    prev: Option<usize>,
    next: Option<usize>,
}

struct LruCache {
    capacity: usize,
    map: HashMap<String, usize>,
    nodes: Vec<Node>,
    head: Option<usize>, // most recently used
    tail: Option<usize>, // least recently used
    free_list: Vec<usize>,
}

impl LruCache {
    fn new(capacity: usize) -> Self {
        LruCache {
            capacity,
            map: HashMap::new(),
            nodes: Vec::new(),
            head: None,
            tail: None,
            free_list: Vec::new(),
        }
    }

    fn alloc_node(&mut self, key: String, value: String) -> usize {
        if let Some(idx) = self.free_list.pop() {
            self.nodes[idx] = Node {
                key,
                value,
                prev: None,
                next: None,
            };
            idx
        } else {
            self.nodes.push(Node {
                key,
                value,
                prev: None,
                next: None,
            });
            self.nodes.len() - 1
        }
    }

    fn unlink(&mut self, idx: usize) {
        let prev = self.nodes[idx].prev;
        let next = self.nodes[idx].next;
        match prev {
            Some(p) => self.nodes[p].next = next,
            None => self.head = next,
        }
        match next {
            Some(n) => self.nodes[n].prev = prev,
            None => self.tail = prev,
        }
        self.nodes[idx].prev = None;
        self.nodes[idx].next = None;
    }

    fn push_front(&mut self, idx: usize) {
        self.nodes[idx].prev = None;
        self.nodes[idx].next = self.head;
        if let Some(h) = self.head {
            self.nodes[h].prev = Some(idx);
        }
        self.head = Some(idx);
        if self.tail.is_none() {
            self.tail = Some(idx);
        }
    }

    fn move_to_front(&mut self, idx: usize) {
        if self.head == Some(idx) {
            return;
        }
        self.unlink(idx);
        self.push_front(idx);
    }

    fn get(&mut self, key: &str) -> Option<String> {
        if self.capacity == 0 {
            return None;
        }
        if let Some(&idx) = self.map.get(key) {
            self.move_to_front(idx);
            Some(self.nodes[idx].value.clone())
        } else {
            None
        }
    }

    fn put(&mut self, key: String, value: String) {
        if self.capacity == 0 {
            return;
        }
        if let Some(&idx) = self.map.get(&key) {
            self.nodes[idx].value = value;
            self.move_to_front(idx);
            return;
        }

        // Evict if at capacity
        if self.map.len() >= self.capacity {
            if let Some(t) = self.tail {
                self.unlink(t);
                let old_key = self.nodes[t].key.clone();
                self.map.remove(&old_key);
                self.free_list.push(t);
            }
        }

        let idx = self.alloc_node(key.clone(), value);
        self.push_front(idx);
        self.map.insert(key, idx);
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut lines = stdin.lock().lines();

    let first = match lines.next() {
        Some(Ok(l)) => l,
        _ => return,
    };
    let capacity: usize = first.trim().parse().unwrap_or(0);
    let mut cache = LruCache::new(capacity);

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

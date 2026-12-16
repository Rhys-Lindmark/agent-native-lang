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
    free: Vec<usize>,
}

impl LruCache {
    fn new(capacity: usize) -> Self {
        LruCache {
            capacity,
            map: HashMap::new(),
            nodes: Vec::new(),
            head: None,
            tail: None,
            free: Vec::new(),
        }
    }

    fn detach(&mut self, idx: usize) {
        let (prev, next) = {
            let node = &self.nodes[idx];
            (node.prev, node.next)
        };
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
        self.nodes[idx].prev = None;
        self.nodes[idx].next = None;
    }

    fn attach_front(&mut self, idx: usize) {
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
        self.detach(idx);
        self.attach_front(idx);
    }

    fn allocate_node(&mut self, key: String, value: String) -> usize {
        if let Some(idx) = self.free.pop() {
            self.nodes[idx] = Node {
                key,
                value,
                prev: None,
                next: None,
            };
            idx
        } else {
            let idx = self.nodes.len();
            self.nodes.push(Node {
                key,
                value,
                prev: None,
                next: None,
            });
            idx
        }
    }

    fn get(&mut self, key: &str) -> Option<&str> {
        if let Some(&idx) = self.map.get(key) {
            self.move_to_front(idx);
            Some(&self.nodes[idx].value)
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
        if self.map.len() == self.capacity {
            if let Some(tail_idx) = self.tail {
                self.detach(tail_idx);
                let old_key = self.nodes[tail_idx].key.clone();
                self.map.remove(&old_key);
                self.free.push(tail_idx);
            }
        }
        let idx = self.allocate_node(key.clone(), value);
        self.attach_front(idx);
        self.map.insert(key, idx);
    }
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let mut out = io::BufWriter::new(io::stdout().lock());

    let capacity: usize = lines
        .next()
        .unwrap()
        .unwrap()
        .trim()
        .parse()
        .unwrap();

    let mut cache = LruCache::new(capacity);

    for line in lines {
        let line = line.unwrap();
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut parts = line.split_whitespace();
        match parts.next() {
            Some("GET") => {
                let k = parts.next().unwrap();
                match cache.get(k) {
                    Some(v) => writeln!(out, "{}", v).unwrap(),
                    None => writeln!(out, "-1").unwrap(),
                }
            }
            Some("PUT") => {
                let k = parts.next().unwrap().to_string();
                let v = parts.next().unwrap().to_string();
                cache.put(k, v);
            }
            _ => {}
        }
    }
}

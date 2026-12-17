use std::io::{self, Read, Write};
use std::collections::HashMap;

struct Node {
    key: String,
    value: String,
    prev: Option<usize>,
    next: Option<usize>,
}

struct LruCache {
    cap: usize,
    map: HashMap<String, usize>,
    nodes: Vec<Node>,
    head: Option<usize>,
    tail: Option<usize>,
    free: Vec<usize>,
}

impl LruCache {
    fn new(cap: usize) -> Self {
        LruCache {
            cap,
            map: HashMap::new(),
            nodes: Vec::new(),
            head: None,
            tail: None,
            free: Vec::new(),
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
        match self.head {
            Some(h) => self.nodes[h].prev = Some(idx),
            None => self.tail = Some(idx),
        }
        self.head = Some(idx);
    }

    fn alloc_node(&mut self, key: String, value: String) -> usize {
        if let Some(idx) = self.free.pop() {
            self.nodes[idx] = Node { key, value, prev: None, next: None };
            idx
        } else {
            self.nodes.push(Node { key, value, prev: None, next: None });
            self.nodes.len() - 1
        }
    }

    fn get(&mut self, key: &str) -> Option<&str> {
        if let Some(&idx) = self.map.get(key) {
            self.unlink(idx);
            self.push_front(idx);
            Some(&self.nodes[idx].value)
        } else {
            None
        }
    }

    fn put(&mut self, key: String, value: String) {
        if self.cap == 0 {
            return;
        }
        if let Some(&idx) = self.map.get(&key) {
            self.nodes[idx].value = value;
            self.unlink(idx);
            self.push_front(idx);
            return;
        }
        let idx = self.alloc_node(key.clone(), value);
        self.push_front(idx);
        self.map.insert(key, idx);
        if self.map.len() > self.cap {
            if let Some(t) = self.tail {
                self.unlink(t);
                let k = self.nodes[t].key.clone();
                self.map.remove(&k);
                self.nodes[t].key = String::new();
                self.nodes[t].value = String::new();
                self.free.push(t);
            }
        }
    }
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        return;
    }
    let mut out = io::BufWriter::new(io::stdout().lock());
    let mut lines = input.split('\n');
    let cap_line = match lines.next() {
        Some(l) => l.trim(),
        None => return,
    };
    let cap: usize = match cap_line.parse() {
        Ok(c) => c,
        Err(_) => {
            let _ = writeln!(out, "ERR");
            return;
        }
    };
    let mut cache = LruCache::new(cap);
    for line in lines {
        let line = line.trim_end_matches('\r');
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let mut parts = trimmed.split_whitespace();
        let cmd = parts.next().unwrap_or("");
        match cmd {
            "GET" => {
                if let Some(k) = parts.next() {
                    match cache.get(k) {
                        Some(v) => {
                            let _ = writeln!(out, "{}", v);
                        }
                        None => {
                            let _ = writeln!(out, "-1");
                        }
                    }
                } else {
                    let _ = writeln!(out, "ERR");
                }
            }
            "PUT" => {
                let k = parts.next();
                let v = parts.next();
                if let (Some(k), Some(v)) = (k, v) {
                    cache.put(k.to_string(), v.to_string());
                } else {
                    let _ = writeln!(out, "ERR");
                }
            }
            _ => {
                let _ = writeln!(out, "ERR");
            }
        }
    }
}

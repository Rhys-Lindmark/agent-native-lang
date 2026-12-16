use std::collections::HashMap;
use std::io::{self, Read, Write};

struct Node {
    key: String,
    value: String,
    prev: usize,
    next: usize,
}

struct LruCache {
    map: HashMap<String, usize>,
    nodes: Vec<Node>,
    head: usize, // most recently used
    tail: usize, // least recently used
    capacity: usize,
}

const NIL: usize = usize::MAX;

impl LruCache {
    fn new(capacity: usize) -> Self {
        LruCache {
            map: HashMap::new(),
            nodes: Vec::new(),
            head: NIL,
            tail: NIL,
            capacity,
        }
    }

    fn unlink(&mut self, idx: usize) {
        let prev = self.nodes[idx].prev;
        let next = self.nodes[idx].next;
        if prev != NIL {
            self.nodes[prev].next = next;
        } else {
            self.head = next;
        }
        if next != NIL {
            self.nodes[next].prev = prev;
        } else {
            self.tail = prev;
        }
        self.nodes[idx].prev = NIL;
        self.nodes[idx].next = NIL;
    }

    fn push_front(&mut self, idx: usize) {
        self.nodes[idx].prev = NIL;
        self.nodes[idx].next = self.head;
        if self.head != NIL {
            self.nodes[self.head].prev = idx;
        }
        self.head = idx;
        if self.tail == NIL {
            self.tail = idx;
        }
    }

    fn get(&mut self, key: &str) -> Option<String> {
        if let Some(&idx) = self.map.get(key) {
            self.unlink(idx);
            self.push_front(idx);
            Some(self.nodes[idx].value.clone())
        } else {
            None
        }
    }

    fn put(&mut self, key: &str, value: &str) {
        if self.capacity == 0 {
            return;
        }
        if let Some(&idx) = self.map.get(key) {
            self.nodes[idx].value = value.to_string();
            self.unlink(idx);
            self.push_front(idx);
        } else {
            if self.map.len() >= self.capacity {
                let tail = self.tail;
                self.unlink(tail);
                let old_key = std::mem::take(&mut self.nodes[tail].key);
                self.map.remove(&old_key);
                // reuse node slot
                self.nodes[tail].key = key.to_string();
                self.nodes[tail].value = value.to_string();
                self.nodes[tail].prev = NIL;
                self.nodes[tail].next = NIL;
                self.map.insert(key.to_string(), tail);
                self.push_front(tail);
            } else {
                let idx = self.nodes.len();
                self.nodes.push(Node {
                    key: key.to_string(),
                    value: value.to_string(),
                    prev: NIL,
                    next: NIL,
                });
                self.map.insert(key.to_string(), idx);
                self.push_front(idx);
            }
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut lines = input.lines();
    let capacity: usize = match lines.next() {
        Some(l) => l.trim().parse().unwrap_or(0),
        None => 0,
    };

    let mut cache = LruCache::new(capacity);
    let mut out = String::new();

    for line in lines {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut parts = line.split_whitespace();
        let cmd = match parts.next() {
            Some(c) => c,
            None => continue,
        };
        match cmd {
            "GET" => {
                if let Some(k) = parts.next() {
                    match cache.get(k) {
                        Some(v) => {
                            out.push_str(&v);
                            out.push('\n');
                        }
                        None => out.push_str("-1\n"),
                    }
                }
            }
            "PUT" => {
                if let (Some(k), Some(v)) = (parts.next(), parts.next()) {
                    cache.put(k, v);
                }
            }
            _ => {}
        }
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    handle.write_all(out.as_bytes()).unwrap();
}

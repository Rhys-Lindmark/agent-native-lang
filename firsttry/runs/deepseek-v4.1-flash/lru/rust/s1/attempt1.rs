use std::collections::HashMap;
use std::io::{self, Read, Write, BufWriter};

// Doubly linked list node indices stored in a vector arena.
// We use usize indices, with usize::MAX as "null".

struct LruCache {
    cap: usize,
    map: HashMap<String, (String, usize)>, // key -> (value, node index)
    // Node arena: (prev, next, key)
    prev: Vec<usize>,
    next: Vec<usize>,
    keys: Vec<String>,
    head: usize, // most recently used
    tail: usize, // least recently used
    free: Vec<usize>,
}

const NULL: usize = usize::MAX;

impl LruCache {
    fn new(cap: usize) -> Self {
        LruCache {
            cap,
            map: HashMap::new(),
            prev: Vec::new(),
            next: Vec::new(),
            keys: Vec::new(),
            head: NULL,
            tail: NULL,
            free: Vec::new(),
        }
    }

    fn alloc(&mut self, key: String) -> usize {
        if let Some(idx) = self.free.pop() {
            self.prev[idx] = NULL;
            self.next[idx] = NULL;
            self.keys[idx] = key;
            idx
        } else {
            let idx = self.prev.len();
            self.prev.push(NULL);
            self.next.push(NULL);
            self.keys.push(key);
            idx
        }
    }

    fn free_node(&mut self, idx: usize) {
        self.keys[idx].clear();
        self.keys[idx].shrink_to_fit();
        self.free.push(idx);
    }

    fn unlink(&mut self, idx: usize) {
        let p = self.prev[idx];
        let n = self.next[idx];
        if p != NULL {
            self.next[p] = n;
        } else {
            self.head = n;
        }
        if n != NULL {
            self.prev[n] = p;
        } else {
            self.tail = p;
        }
        self.prev[idx] = NULL;
        self.next[idx] = NULL;
    }

    fn push_front(&mut self, idx: usize) {
        self.prev[idx] = NULL;
        self.next[idx] = self.head;
        if self.head != NULL {
            self.prev[self.head] = idx;
        }
        self.head = idx;
        if self.tail == NULL {
            self.tail = idx;
        }
    }

    fn get(&mut self, key: &str) -> Option<&str> {
        if let Some(&(_, idx)) = self.map.get(key) {
            // move to front
            if self.head != idx {
                self.unlink(idx);
                self.push_front(idx);
            }
            let idx2 = self.map.get(key).unwrap().1;
            Some(&self.map.get(key).unwrap().0)
        } else {
            None
        }
    }

    fn put(&mut self, key: String, val: String) {
        if self.cap == 0 {
            return;
        }
        if let Some(&(_, idx)) = self.map.get(&key) {
            // update value, move to front
            if let Some(entry) = self.map.get_mut(&key) {
                entry.0 = val;
            }
            if self.head != idx {
                self.unlink(idx);
                self.push_front(idx);
            }
        } else {
            // insert
            if self.map.len() >= self.cap {
                // evict tail
                let t = self.tail;
                if t != NULL {
                    self.unlink(t);
                    let k = std::mem::take(&mut self.keys[t]);
                    self.map.remove(&k);
                    self.free_node(t);
                }
            }
            let idx = self.alloc(key.clone());
            self.push_front(idx);
            self.map.insert(key, (val, idx));
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut out = BufWriter::new(io::stdout());

    let mut lines = input.lines();
    let cap_line = match lines.next() {
        Some(l) => l.trim(),
        None => {
            return;
        }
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
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut parts = line.split_whitespace();
        let cmd = parts.next().unwrap();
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
                if let (Some(k), Some(v)) = (parts.next(), parts.next()) {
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
    let _ = out.flush();
}

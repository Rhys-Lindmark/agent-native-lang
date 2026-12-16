use std::collections::HashMap;
use std::io::{self, BufRead, Write};

struct Node {
    key: String,
    value: String,
    prev: usize,
    next: usize,
}

struct LruCache {
    cap: usize,
    map: HashMap<String, usize>,
    nodes: Vec<Option<Node>>,
    head: usize, // most recently used
    tail: usize, // least recently used
    free: Vec<usize>,
}

const NIL: usize = usize::MAX;

impl LruCache {
    fn new(cap: usize) -> Self {
        LruCache {
            cap,
            map: HashMap::new(),
            nodes: Vec::new(),
            head: NIL,
            tail: NIL,
            free: Vec::new(),
        }
    }

    fn alloc(&mut self, key: String, value: String) -> usize {
        if let Some(idx) = self.free.pop() {
            self.nodes[idx] = Some(Node { key, value, prev: NIL, next: NIL });
            idx
        } else {
            self.nodes.push(Some(Node { key, value, prev: NIL, next: NIL }));
            self.nodes.len() - 1
        }
    }

    fn unlink(&mut self, idx: usize) {
        let (prev, next) = {
            let n = self.nodes[idx].as_ref().unwrap();
            (n.prev, n.next)
        };
        if prev != NIL {
            self.nodes[prev].as_mut().unwrap().next = next;
        } else {
            self.head = next;
        }
        if next != NIL {
            self.nodes[next].as_mut().unwrap().prev = prev;
        } else {
            self.tail = prev;
        }
    }

    fn push_front(&mut self, idx: usize) {
        {
            let n = self.nodes[idx].as_mut().unwrap();
            n.prev = NIL;
            n.next = self.head;
        }
        if self.head != NIL {
            self.nodes[self.head].as_mut().unwrap().prev = idx;
        }
        self.head = idx;
        if self.tail == NIL {
            self.tail = idx;
        }
    }

    fn move_to_front(&mut self, idx: usize) {
        if self.head == idx {
            return;
        }
        self.unlink(idx);
        self.push_front(idx);
    }

    fn get(&mut self, key: &str) -> Option<String> {
        if let Some(&idx) = self.map.get(key) {
            self.move_to_front(idx);
            Some(self.nodes[idx].as_ref().unwrap().value.clone())
        } else {
            None
        }
    }

    fn put(&mut self, key: String, value: String) {
        if self.cap == 0 {
            return;
        }
        if let Some(&idx) = self.map.get(&key) {
            self.nodes[idx].as_mut().unwrap().value = value;
            self.move_to_front(idx);
            return;
        }
        if self.map.len() >= self.cap {
            let tail = self.tail;
            self.unlink(tail);
            let old_key = self.nodes[tail].as_ref().unwrap().key.clone();
            self.map.remove(&old_key);
            self.nodes[tail] = None;
            self.free.push(tail);
        }
        let idx = self.alloc(key.clone(), value);
        self.map.insert(key, idx);
        self.push_front(idx);
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut lines = stdin.lock().lines();

    let cap: usize = match lines.next() {
        Some(Ok(line)) => line.trim().parse().unwrap_or(0),
        _ => return,
    };

    let mut cache = LruCache::new(cap);

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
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
                            let _ = writeln!(out, "{}", v);
                        }
                        None => {
                            let _ = writeln!(out, "-1");
                        }
                    }
                }
            }
            "PUT" => {
                if let (Some(k), Some(v)) = (parts.next(), parts.next()) {
                    cache.put(k.to_string(), v.to_string());
                }
            }
            _ => {}
        }
    }
}

use std::collections::HashMap;
use std::io::{self, BufRead, Write};

struct LRUCache {
    capacity: usize,
    map: HashMap<String, (String, u64)>,
    clock: u64,
}

impl LRUCache {
    fn new(capacity: usize) -> Self {
        LRUCache {
            capacity,
            map: HashMap::new(),
            clock: 0,
        }
    }

    fn get(&mut self, key: &str) -> Option<&str> {
        if self.capacity == 0 {
            return None;
        }
        self.clock += 1;
        let now = self.clock;
        if let Some(entry) = self.map.get_mut(key) {
            entry.1 = now;
            Some(entry.0.as_str())
        } else {
            None
        }
    }

    fn put(&mut self, key: String, value: String) {
        if self.capacity == 0 {
            return;
        }
        self.clock += 1;
        let now = self.clock;
        if self.map.contains_key(&key) {
            if let Some(entry) = self.map.get_mut(&key) {
                entry.0 = value;
                entry.1 = now;
            }
            return;
        }
        if self.map.len() >= self.capacity {
            // Find LRU key
            let mut lru_key: Option<String> = None;
            let mut lru_time = u64::MAX;
            for (k, (_, t)) in &self.map {
                if *t < lru_time {
                    lru_time = *t;
                    lru_key = Some(k.clone());
                }
            }
            if let Some(k) = lru_key {
                self.map.remove(&k);
            }
        }
        self.map.insert(key, (value, now));
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut lines = stdin.lock().lines();
    let cap_line = match lines.next() {
        Some(Ok(l)) => l,
        _ => return,
    };
    let capacity: usize = cap_line.trim().parse().unwrap_or(0);
    let mut cache = LRUCache::new(capacity);

    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let mut parts = trimmed.split_whitespace();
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

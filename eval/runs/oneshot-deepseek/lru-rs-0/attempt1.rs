use std::collections::HashMap;
use std::io::{self, BufRead, Write};

struct LruCache {
    capacity: usize,
    map: HashMap<String, (String, u64)>, // key -> (value, timestamp)
    counter: u64,
}

impl LruCache {
    fn new(capacity: usize) -> Self {
        LruCache {
            capacity,
            map: HashMap::new(),
            counter: 0,
        }
    }

    fn get(&mut self, key: &str) -> Option<&str> {
        if let Some(entry) = self.map.get_mut(key) {
            self.counter += 1;
            entry.1 = self.counter;
            Some(&entry.0)
        } else {
            None
        }
    }

    fn put(&mut self, key: String, value: String) {
        if self.capacity == 0 {
            return;
        }
        self.counter += 1;
        let ts = self.counter;
        if let Some(entry) = self.map.get_mut(&key) {
            entry.0 = value;
            entry.1 = ts;
            return;
        }
        if self.map.len() >= self.capacity {
            // Evict least recently used
            let lru_key = self
                .map
                .iter()
                .min_by_key(|(_, (_, t))| *t)
                .map(|(k, _)| k.clone())
                .unwrap();
            self.map.remove(&lru_key);
        }
        self.map.insert(key, (value, ts));
    }
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let cap_line = match lines.next() {
        Some(Ok(l)) => l,
        _ => return,
    };
    let capacity: usize = cap_line.trim().parse().unwrap_or(0);
    let mut cache = LruCache::new(capacity);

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
        let cmd = match parts.next() {
            Some(c) => c,
            None => continue,
        };
        match cmd {
            "GET" => {
                let key = match parts.next() {
                    Some(k) => k,
                    None => continue,
                };
                match cache.get(key) {
                    Some(v) => {
                        writeln!(out, "{}", v).unwrap();
                    }
                    None => {
                        writeln!(out, "-1").unwrap();
                    }
                }
            }
            "PUT" => {
                let key = match parts.next() {
                    Some(k) => k.to_string(),
                    None => continue,
                };
                let value = match parts.next() {
                    Some(v) => v.to_string(),
                    None => continue,
                };
                cache.put(key, value);
            }
            _ => {}
        }
    }
}

use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let capacity_line = lines.next().expect("Missing capacity line");
    let capacity: usize = capacity_line.expect("Failed to read capacity line")
        .trim()
        .parse()
        .expect("Invalid capacity");

    let mut cache: HashMap<String, String> = HashMap::new();
    let mut lru_order: Vec<String> = Vec::new();

    while let Some(Ok(line)) = lines.next() {
        if line.trim().is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        match parts[0] {
            "GET" => {
                if parts.len() != 2 {
                    continue;
                }
                let key = parts[1];
                if let Some(value) = cache.get(key) {
                    println!("{}", value);
                    // Update LRU order - move key to end
                    if let Some(pos) = lru_order.iter().position(|x| x == key) {
                        lru_order.remove(pos);
                    }
                    lru_order.push(key.to_string());
                } else {
                    println!("-1");
                }
            }
            "PUT" => {
                if parts.len() != 3 {
                    continue;
                }
                let key = parts[1];
                let value = parts[2];

                if capacity > 0 {
                    // Update or insert the key-value pair
                    cache.insert(key.to_string(), value.to_string());

                    // Update LRU order - move key to end or add it
                    if let Some(pos) = lru_order.iter().position(|x| x == key) {
                        lru_order.remove(pos);
                    }
                    lru_order.push(key.to_string());

                    // Evict least recently used if capacity exceeded
                    if lru_order.len() > capacity {
                        if let Some(lru_key) = lru_order.remove(0) {
                            cache.remove(&lru_key);
                        }
                    }
                }
            }
            _ => {}
        }
    }
}

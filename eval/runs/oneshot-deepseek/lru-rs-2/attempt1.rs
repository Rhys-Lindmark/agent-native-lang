use std::collections::HashMap;
use std::io::{self, BufRead, Write};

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

    // Map key -> (value, timestamp). Timestamp encodes recency.
    let mut map: HashMap<String, (String, u64)> = HashMap::new();
    let mut clock: u64 = 0;

    // For eviction we need to find the least recently used key. With capacity up to
    // 100000 and potentially many operations, a naive O(n) scan per eviction could be
    // O(n*m). We use a simple approach: maintain the map and, on eviction, find the
    // minimum timestamp. To keep this efficient enough, we can track a min-heap of
    // (timestamp, key) with lazy deletion.
    use std::collections::BinaryHeap;
    use std::cmp::Reverse;
    let mut heap: BinaryHeap<Reverse<(u64, String)>> = BinaryHeap::new();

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
        let op = match parts.next() {
            Some(o) => o,
            None => continue,
        };
        match op {
            "GET" => {
                let k = match parts.next() {
                    Some(k) => k,
                    None => continue,
                };
                if let Some((v, ts)) = map.get_mut(k) {
                    clock += 1;
                    *ts = clock;
                    heap.push(Reverse((clock, k.to_string())));
                    let _ = writeln!(out, "{}", v);
                } else {
                    let _ = writeln!(out, "-1");
                }
            }
            "PUT" => {
                let k = match parts.next() {
                    Some(k) => k,
                    None => continue,
                };
                let v = match parts.next() {
                    Some(v) => v,
                    None => continue,
                };
                if capacity == 0 {
                    continue;
                }
                clock += 1;
                map.insert(k.to_string(), (v.to_string(), clock));
                heap.push(Reverse((clock, k.to_string())));
                while map.len() > capacity {
                    // Evict least recently used.
                    if let Some(Reverse((ts, key))) = heap.pop() {
                        if let Some((_, cur_ts)) = map.get(&key) {
                            if *cur_ts == ts {
                                map.remove(&key);
                            }
                        }
                    } else {
                        break;
                    }
                }
            }
            _ => {}
        }
    }
}

use std::collections::HashMap;
use std::collections::BinaryHeap;
use std::cmp::Ordering;
use std::io::{self, BufRead, Write};

#[derive(Eq)]
struct Entry {
    priority: i64,
    seq: u64,
    name: String,
}

impl PartialEq for Entry {
    fn eq(&self, other: &Self) -> bool {
        self.priority == other.priority && self.seq == other.seq
    }
}

impl Ord for Entry {
    fn cmp(&self, other: &Self) -> Ordering {
        self.priority.cmp(&other.priority)
            .then(other.seq.cmp(&self.seq))
    }
}

impl PartialOrd for Entry {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut heap: BinaryHeap<Entry> = BinaryHeap::new();
    let mut waiting: HashMap<String, (i64, u64)> = HashMap::new();
    let mut seq_counter: u64 = 0;
    let mut count: usize = 0;

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let mut parts = line.split(' ');
        let cmd = parts.next().unwrap();
        match cmd {
            "ADD" => {
                let name = parts.next().unwrap().to_string();
                let p: i64 = parts.next().unwrap().parse().unwrap();
                if waiting.contains_key(&name) {
                    let _ = writeln!(out, "ERR");
                } else {
                    let seq = seq_counter;
                    seq_counter += 1;
                    waiting.insert(name.clone(), (p, seq));
                    heap.push(Entry { priority: p, seq, name });
                    count += 1;
                    let _ = writeln!(out, "OK");
                }
            }
            "RUN" => {
                loop {
                    match heap.peek() {
                        None => {
                            let _ = writeln!(out, "IDLE");
                            break;
                        }
                        Some(top) => {
                            if let Some(&(p, s)) = waiting.get(&top.name) {
                                if p == top.priority && s == top.seq {
                                    let name = top.name.clone();
                                    heap.pop();
                                    waiting.remove(&name);
                                    count -= 1;
                                    let _ = writeln!(out, "{}", name);
                                    break;
                                } else {
                                    heap.pop();
                                }
                            } else {
                                heap.pop();
                            }
                        }
                    }
                }
            }
            "PEEK" => {
                loop {
                    match heap.peek() {
                        None => {
                            let _ = writeln!(out, "IDLE");
                            break;
                        }
                        Some(top) => {
                            if let Some(&(p, s)) = waiting.get(&top.name) {
                                if p == top.priority && s == top.seq {
                                    let _ = writeln!(out, "{}", top.name);
                                    break;
                                } else {
                                    heap.pop();
                                }
                            } else {
                                heap.pop();
                            }
                        }
                    }
                }
            }
            "BOOST" => {
                let name = parts.next().unwrap().to_string();
                let d: i64 = parts.next().unwrap().parse().unwrap();
                if let Some(&(p, _)) = waiting.get(&name) {
                    let newp = p + d;
                    let seq = seq_counter;
                    seq_counter += 1;
                    waiting.insert(name.clone(), (newp, seq));
                    heap.push(Entry { priority: newp, seq, name });
                    let _ = writeln!(out, "OK");
                } else {
                    let _ = writeln!(out, "ERR");
                }
            }
            "COUNT" => {
                let _ = writeln!(out, "{}", count);
            }
            _ => {}
        }
    }
}

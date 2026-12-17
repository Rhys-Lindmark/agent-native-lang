use std::collections::{BinaryHeap, HashMap};
use std::cmp::Ordering;
use std::io::{self, BufRead, Write};

#[derive(Debug)]
struct Task {
    name: String,
    priority: i64,
    seq: u64,
}

impl PartialEq for Task {
    fn eq(&self, other: &Self) -> bool {
        self.priority == other.priority && self.seq == other.seq
    }
}
impl Eq for Task {}
impl PartialOrd for Task {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}
impl Ord for Task {
    fn cmp(&self, other: &Self) -> Ordering {
        // max-heap: higher priority first; for ties, earlier seq first (smaller seq = higher priority)
        self.priority
            .cmp(&other.priority)
            .then_with(|| other.seq.cmp(&self.seq))
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut heap: BinaryHeap<Task> = BinaryHeap::new();
    let mut waiting: HashMap<String, (i64, u64)> = HashMap::new();
    let mut counter: u64 = 0;
    let mut next_seq: u64 = 0;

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
                    writeln!(out, "ERR").unwrap();
                } else {
                    let seq = next_seq;
                    next_seq += 1;
                    counter += 1;
                    waiting.insert(name.clone(), (p, seq));
                    heap.push(Task { name, priority: p, seq });
                    writeln!(out, "OK").unwrap();
                }
            }
            "RUN" => {
                loop {
                    match heap.peek() {
                        None => {
                            writeln!(out, "IDLE").unwrap();
                            break;
                        }
                        Some(t) => {
                            let key = &t.name;
                            match waiting.get(key) {
                                Some(&(p, seq)) if p == t.priority && seq == t.seq => {
                                    let t = heap.pop().unwrap();
                                    waiting.remove(&t.name);
                                    counter -= 1;
                                    writeln!(out, "{}", t.name).unwrap();
                                    break;
                                }
                                _ => {
                                    heap.pop();
                                }
                            }
                        }
                    }
                }
            }
            "PEEK" => {
                loop {
                    match heap.peek() {
                        None => {
                            writeln!(out, "IDLE").unwrap();
                            break;
                        }
                        Some(t) => {
                            let key = &t.name;
                            match waiting.get(key) {
                                Some(&(p, seq)) if p == t.priority && seq == t.seq => {
                                    writeln!(out, "{}", t.name).unwrap();
                                    break;
                                }
                                _ => {
                                    heap.pop();
                                }
                            }
                        }
                    }
                }
            }
            "BOOST" => {
                let name = parts.next().unwrap().to_string();
                let d: i64 = parts.next().unwrap().parse().unwrap();
                match waiting.get(&name) {
                    Some(&(p, _)) => {
                        let newp = p + d;
                        let seq = next_seq;
                        next_seq += 1;
                        waiting.insert(name.clone(), (newp, seq));
                        heap.push(Task { name, priority: newp, seq });
                        writeln!(out, "OK").unwrap();
                    }
                    None => {
                        writeln!(out, "ERR").unwrap();
                    }
                }
            }
            "COUNT" => {
                writeln!(out, "{}", counter).unwrap();
            }
            _ => {}
        }
    }
}

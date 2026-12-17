use std::io::{self, BufRead};
use std::collections::HashMap;

struct Task {
    priority: i64,
    seq: usize,
    name: String,
}

struct PriorityQueue {
    heap: Vec<Task>,
    pos_map: HashMap<String, usize>,
    counter: usize,
}

impl PriorityQueue {
    fn new() -> Self {
        Self {
            heap: Vec::new(),
            pos_map: HashMap::new(),
            counter: 0,
        }
    }

    fn compare_tasks(a: &Task, b: &Task) -> std::cmp::Ordering {
        if a.priority != b.priority {
            a.priority.cmp(&b.priority)
        } else {
            // Earliest wins = Smaller sequence number wins.
            // Since we are implementing a Max-Heap, the "Greater" task is the one that should be at the top.
            // Therefore, if priorities are equal, the one with the SMALLER sequence number is considered "Greater".
            b.seq.cmp(&a.seq)
        }
    }

    fn swap(&mut self, i: usize, j: usize) {
        self.pos_map.insert(self.heap[i].name.clone(), j);
        self.pos_map.insert(self.heap[j].name.clone(), i);
        self.heap.swap(i, j);
    }

    fn bubble_up(&mut self, mut idx: usize) {
        while idx > 0 {
            let parent = (idx - 1) / 2;
            if Self::compare_tasks(&self.heap[idx], &self.heap[parent]) == std::cmp::Ordering::Greater {
                self.swap(idx, parent);
                idx = parent;
            } else {
                break;
            }
        }
    }

    fn bubble_down(&mut self, mut idx: usize) {
        let len = self.heap.len();
        loop {
            let mut largest = idx;
            let left = 2 * idx + 1;
            let right = 2 * idx + 2;
            if left < len && Self::compare_tasks(&self.heap[left], &self.heap[largest]) == std::cmp::Ordering::Greater {
                largest = left;
            }
            if right < len && Self::compare_tasks(&self.heap[right], &self.heap[largest]) == std::cmp::Ordering::Greater {
                largest = right;
            }
            if largest != idx {
                self.swap(idx, largest);
                idx = largest;
            } else {
                break;
            }
        }
    }

    fn push(&mut self, name: String, priority: i64) -> bool {
        if self.pos_map.contains_key(&name) {
            return false;
        }
        self.counter += 1;
        let task = Task { priority, seq: self.counter, name: name.clone() };
        self.heap.push(task);
        let idx = self.heap.len() - 1;
        self.pos_map.insert(name, idx);
        self.bubble_up(idx);
        true
    }

    fn pop(&mut self) -> Option<String> {
        if self.heap.is_empty() { return None; }
        let root_name = self.heap[0].name.clone();
        self.pos_map.remove(&root_name);
        let last = self.heap.pop().unwrap();
        if !self.heap.is_empty() {
            self.heap[0] = last;
            self.pos_map.insert(self.heap[0].name.clone(), 0);
            self.bubble_down(0);
        }
        Some(root_name)
    }

    fn peek(&self) -> Option<String> {
        self.heap.get(0).map(|t| t.name.clone())
    }

    fn boost(&mut self, name: &str, d: i64) -> bool {
        if let Some(&idx) = self.pos_map.get(name) {
            self.counter += 1;
            self.heap[idx].priority += d;
            self.heap[idx].seq = self.counter;
            self.bubble_up(idx);
            let new_idx = *self.pos_map.get(name).unwrap();
            self.bubble_down(new_idx);
            true
        } else {
            false
        }
    }

    fn len(&self) -> usize {
        self.heap.len()
    }
}

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();
    let mut pq = PriorityQueue::new();

    for line in reader.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() { continue; }
        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        if parts.is_empty() { continue; }
        match parts[0] {
            "ADD" => {
                if parts.len() == 3 {
                    let name = parts[1].to_string();
                    if let Ok(p) = parts[2].parse::<i64>() {
                        if pq.push(name, p) { println!("OK"); } else { println!("ERR"); }
                    }
                }
            }
            "RUN" => {
                match pq.pop() {
                    Some(name) => println!("{}", name),
                    None => println!("IDLE"),
                }
            }
            "PEEK" => {
                match pq.peek() {
                    Some(name) => println!("{}", name),
                    None => println!("IDLE"),
                }
            }
            "BOOST" => {
                if parts.len() == 3 {
                    let name = parts[1];
                    if let Ok(d) = parts[2].parse::<i64>() {
                        if pq.boost(name, d) { println!("OK"); } else { println!("ERR"); }
                    }
                }
            }
            "COUNT" => println!("{}", pq.len()),
            _ => {}
        }
    }
}

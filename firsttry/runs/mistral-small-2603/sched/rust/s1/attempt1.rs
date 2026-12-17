use std::collections::{BinaryHeap, HashMap};
use std::io::{self, BufRead};

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Task {
    priority: i64,
    order: u64,
    name: String,
}

struct Scheduler {
    heap: BinaryHeap<Task>,
    map: HashMap<String, Task>,
    counter: u64,
}

impl Scheduler {
    fn new() -> Self {
        Scheduler {
            heap: BinaryHeap::new(),
            map: HashMap::new(),
            counter: 0,
        }
    }

    fn add(&mut self, name: String, priority: i64) -> &'static str {
        if self.map.contains_key(&name) {
            return "ERR";
        }
        let task = Task {
            priority,
            order: self.counter,
            name: name.clone(),
        };
        self.heap.push(task);
        self.map.insert(name, task);
        self.counter += 1;
        "OK"
    }

    fn run(&mut self) -> String {
        match self.heap.pop() {
            Some(task) => {
                self.map.remove(&task.name);
                task.name
            }
            None => "IDLE".to_string(),
        }
    }

    fn peek(&self) -> String {
        match self.heap.peek() {
            Some(task) => task.name.clone(),
            None => "IDLE".to_string(),
        }
    }

    fn boost(&mut self, name: String, delta: i64) -> &'static str {
        if let Some(task) = self.map.get_mut(&name) {
            // Remove old task from heap (lazy removal)
            // We'll just push a new one with updated priority
            let new_task = Task {
                priority: task.priority + delta,
                order: self.counter,
                name: name.clone(),
            };
            self.heap.push(new_task);
            *task = new_task;
            self.counter += 1;
            "OK"
        } else {
            "ERR"
        }
    }

    fn count(&self) -> String {
        self.map.len().to_string()
    }
}

fn main() {
    let stdin = io::stdin();
    let mut scheduler = Scheduler::new();

    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split(' ').collect();
        match parts[0] {
            "ADD" => {
                let name = parts[1].to_string();
                let priority = parts[2].parse().unwrap();
                println!("{}", scheduler.add(name, priority));
            }
            "RUN" => {
                println!("{}", scheduler.run());
            }
            "PEEK" => {
                println!("{}", scheduler.peek());
            }
            "BOOST" => {
                let name = parts[1].to_string();
                let delta = parts[2].parse().unwrap();
                println!("{}", scheduler.boost(name, delta));
            }
            "COUNT" => {
                println!("{}", scheduler.count());
            }
            _ => {}
        }
    }
}

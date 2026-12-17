use std::collections::HashMap;
use std::io::{self, BufRead};

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Priority(i64);

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Time(u64);

#[derive(Debug)]
struct Task {
    name: String,
    priority: Priority,
    time: Time,
}

#[derive(Debug)]
struct Scheduler {
    tasks: HashMap<String, Task>,
    time_counter: Time,
}

impl Scheduler {
    fn new() -> Self {
        Scheduler {
            tasks: HashMap::new(),
            time_counter: Time(0),
        }
    }

    fn add(&mut self, name: String, priority: i64) -> Result<(), ()> {
        if self.tasks.contains_key(&name) {
            return Err(());
        }
        let time = self.time_counter;
        self.time_counter.0 += 1;
        self.tasks.insert(
            name.clone(),
            Task {
                name,
                priority: Priority(priority),
                time,
            },
        );
        Ok(())
    }

    fn run(&mut self) -> Option<String> {
        if self.tasks.is_empty() {
            return None;
        }

        let mut max_priority = Priority(i64::MIN);
        let mut min_time = Time(u64::MAX);
        let mut candidate = None;

        for (name, task) in self.tasks.iter() {
            if task.priority > max_priority
                || (task.priority == max_priority && task.time < min_time)
            {
                max_priority = task.priority;
                min_time = task.time;
                candidate = Some(name.as_str());
            }
        }

        candidate.map(|name| {
            let task = self.tasks.remove(name).unwrap();
            task.name
        })
    }

    fn peek(&self) -> Option<&String> {
        if self.tasks.is_empty() {
            return None;
        }

        let mut max_priority = Priority(i64::MIN);
        let mut min_time = Time(u64::MAX);

        for task in self.tasks.values() {
            if task.priority > max_priority
                || (task.priority == max_priority && task.time < min_time)
            {
                max_priority = task.priority;
                min_time = task.time;
            }
        }

        self.tasks
            .values()
            .filter(|task| task.priority == max_priority && task.time == min_time)
            .map(|task| &task.name)
            .next()
    }

    fn boost(&mut self, name: &str, d: i64) -> Result<(), ()> {
        if let Some(task) = self.tasks.get_mut(name) {
            let new_priority = task.priority.0.saturating_add(d);
            task.priority = Priority(new_priority);
            task.time = self.time_counter;
            self.time_counter.0 += 1;
            Ok(())
        } else {
            Err(())
        }
    }

    fn count(&self) -> usize {
        self.tasks.len()
    }
}

fn main() {
    let stdin = io::stdin();
    let mut scheduler = Scheduler::new();
    let mut output = Vec::new();

    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        match parts[0] {
            "ADD" => {
                let name = parts[1].to_string();
                let priority = parts[2].parse::<i64>().unwrap();
                match scheduler.add(name, priority) {
                    Ok(_) => output.push("OK".to_string()),
                    Err(_) => output.push("ERR".to_string()),
                }
            }
            "RUN" => {
                if let Some(name) = scheduler.run() {
                    output.push(name);
                } else {
                    output.push("IDLE".to_string());
                }
            }
            "PEEK" => {
                if let Some(name) = scheduler.peek() {
                    output.push(name.clone());
                } else {
                    output.push("IDLE".to_string());
                }
            }
            "BOOST" => {
                let name = parts[1];
                let d = parts[2].parse::<i64>().unwrap();
                match scheduler.boost(name, d) {
                    Ok(_) => output.push("OK".to_string()),
                    Err(_) => output.push("ERR".to_string()),
                }
            }
            "COUNT" => {
                output.push(scheduler.count().to_string());
            }
            _ => {}
        }
    }

    for line in output {
        println!("{}");
    }
}

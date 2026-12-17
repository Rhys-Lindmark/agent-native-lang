use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let n = match lines.next() {
        Some(Ok(line)) => line.trim().parse::<usize>().unwrap_or(0),
        _ => return,
    };

    let mut intervals = Vec::with_capacity(n);
    for line in lines {
        let line = match line {
            Ok(line) => line,
            Err(_) => break,
        };
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() != 2 {
            continue;
        }
        if let (Ok(a), Ok(b)) = (parts[0].parse::<i32>(), parts[1].parse::<i32>()) {
            intervals.push((a, b));
        }
    }

    if intervals.is_empty() {
        return;
    }

    intervals.sort();

    let mut merged = Vec::new();
    let mut current = intervals[0];

    for &interval in &intervals[1..] {
        if interval.0 <= current.1 + 1 {
            current.1 = current.1.max(interval.1);
        } else {
            merged.push(current);
            current = interval;
        }
    }
    merged.push(current);

    for interval in merged {
        println!("{} {}", interval.0, interval.1);
    }
}

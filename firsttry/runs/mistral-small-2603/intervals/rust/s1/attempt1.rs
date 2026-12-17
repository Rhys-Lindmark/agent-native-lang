use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines().map(|l| l.unwrap());

    let n: usize = match lines.next() {
        Some(line) => line.trim().parse().unwrap_or(0),
        None => return,
    };

    if n == 0 {
        return;
    }

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);

    for line in lines.take(n) {
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() != 2 {
            continue;
        }
        if let (Ok(a), Ok(b)) = (parts[0].parse::<i32>(), parts[1].parse::<i32>()) {
            if a <= b {
                intervals.push((a, b));
            }
        }
    }

    if intervals.is_empty() {
        return;
    }

    intervals.sort_by_key(|&(a, b)| (a, b));

    let mut merged = Vec::new();
    let mut current_start = intervals[0].0;
    let mut current_end = intervals[0].1;

    for &(start, end) in intervals.iter().skip(1) {
        if start <= current_end + 1 {
            current_end = current_end.max(end);
        } else {
            merged.push((current_start, current_end));
            current_start = start;
            current_end = end;
        }
    }
    merged.push((current_start, current_end));

    for (a, b) in merged {
        println!("{} {}", a, b);
    }
}

use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Read n
    let first_line = match lines.next() {
        Some(Ok(line)) => line,
        _ => return,
    };

    let n: usize = match first_line.trim().parse() {
        Ok(val) => val,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    if n == 0 {
        return;
    }

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);

    for (i, line_result) in lines.enumerate() {
        if i >= n {
            break;
        }
        let line = match line_result {
            Ok(l) => l,
            Err(_) => {
                println!("ERR");
                return;
            }
        };

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() != 2 {
            println!("ERR");
            return;
        }

        let a: i32 = match parts[0].parse() {
            Ok(v) => v,
            Err(_) => {
                println!("ERR");
                return;
            }
        };

        let b: i32 = match parts[1].parse() {
            Ok(v) => v,
            Err(_) => {
                println!("ERR");
                return;
            }
        };

        if a > b {
            println!("ERR");
            return;
        }

        intervals.push((a, b));
    }

    if intervals.len() != n {
        println!("ERR");
        return;
    }

    // Sort by start, then by end
    intervals.sort_by(|a, b| a.0.cmp(&b.0).then(a.1.cmp(&b.1)));

    // Merge overlapping or adjacent intervals
    let mut merged: Vec<(i32, i32)> = Vec::new();
    let mut current_start = intervals[0].0;
    let mut current_end = intervals[0].1;

    for &(start, end) in &intervals[1..] {
        // Check if they overlap or are adjacent
        // Adjacent means current_end + 1 >= start
        // Overlap means start <= current_end
        // Combined condition: start <= current_end + 1
        // But we need to be careful with overflow since values fit in i32.
        // If current_end is i32::MAX, current_end + 1 overflows.
        // However, if current_end is i32::MAX, any subsequent interval must have start <= i32::MAX.
        // Since a <= b and values fit in i32, start is at most i32::MAX.
        // If current_end == i32::MAX, then start <= i32::MAX is always true for valid inputs.
        // So they would merge if start <= current_end (which is always true since start <= i32::MAX = current_end).
        // Let's handle it safely.

        let should_merge = if current_end == i32::MAX {
            // Any interval with start <= i32::MAX will merge because start <= current_end is true
            // Actually, since start is an i32, start <= i32::MAX is always true.
            // And adjacency/overlap: [x, MAX] and [y, z] where y <= MAX.
            // If y <= MAX, then y <= current_end, so they overlap or touch? 
            // Wait, if current_end is MAX, the interval covers everything up to MAX.
            // Any next interval starting at some value <= MAX will overlap with [current_start, MAX]?
            // Only if start <= current_end. Yes, start <= MAX is always true.
            // So they merge.
            true
        } else {
            start <= current_end + 1
        };

        if should_merge {
            if end > current_end {
                current_end = end;
            }
        } else {
            merged.push((current_start, current_end));
            current_start = start;
            current_end = end;
        }
    }
    merged.push((current_start, current_end));

    // Print results
    let stdout = io::stdout();
    let mut handle = stdout.lock();
    use std::io::Write;
    for &(start, end) in &merged {
        writeln!(handle, "{} {}", start, end).unwrap();
    }
}

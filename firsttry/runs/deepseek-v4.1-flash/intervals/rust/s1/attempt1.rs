use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    let mut tokens = input.split_whitespace();
    let n: usize = match tokens.next() {
        Some(s) => match s.parse() {
            Ok(v) => v,
            Err(_) => {
                println!("ERR");
                return;
            }
        },
        None => {
            println!("ERR");
            return;
        }
    };

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);
    for _ in 0..n {
        let a: i32 = match tokens.next().and_then(|s| s.parse().ok()) {
            Some(v) => v,
            None => {
                println!("ERR");
                return;
            }
        };
        let b: i32 = match tokens.next().and_then(|s| s.parse().ok()) {
            Some(v) => v,
            None => {
                println!("ERR");
                return;
            }
        };
        intervals.push((a, b));
    }

    if intervals.is_empty() {
        return;
    }

    intervals.sort_unstable();

    let mut merged: Vec<(i32, i32)> = Vec::new();
    let (mut cur_a, mut cur_b) = intervals[0];

    for &(a, b) in &intervals[1..] {
        // Merge if overlapping or adjacent: a <= cur_b + 1
        if a as i64 <= cur_b as i64 + 1 {
            if b > cur_b {
                cur_b = b;
            }
        } else {
            merged.push((cur_a, cur_b));
            cur_a = a;
            cur_b = b;
        }
    }
    merged.push((cur_a, cur_b));

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (a, b) in merged {
        let _ = writeln!(out, "{} {}", a, b);
    }
}

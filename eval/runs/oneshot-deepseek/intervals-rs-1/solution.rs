use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut tokens = input.split_whitespace();

    let n: usize = match tokens.next() {
        Some(s) => s.parse().unwrap(),
        None => return,
    };

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);
    for _ in 0..n {
        let a: i32 = tokens.next().unwrap().parse().unwrap();
        let b: i32 = tokens.next().unwrap().parse().unwrap();
        intervals.push((a, b));
    }

    intervals.sort_unstable();

    let mut merged: Vec<(i32, i32)> = Vec::new();
    for (a, b) in intervals {
        if let Some(last) = merged.last_mut() {
            // merge if overlap or adjacent: a <= last.1 + 1
            if a as i64 <= last.1 as i64 + 1 {
                if b > last.1 {
                    last.1 = b;
                }
                continue;
            }
        }
        merged.push((a, b));
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (a, b) in merged {
        writeln!(out, "{} {}", a, b).unwrap();
    }
}

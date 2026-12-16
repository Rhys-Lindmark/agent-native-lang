use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut iter = input.split_whitespace();

    let n: usize = match iter.next() {
        Some(s) => s.parse().unwrap(),
        None => return,
    };

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);
    for _ in 0..n {
        let a: i32 = iter.next().unwrap().parse().unwrap();
        let b: i32 = iter.next().unwrap().parse().unwrap();
        intervals.push((a, b));
    }

    if intervals.is_empty() {
        return;
    }

    intervals.sort_unstable();

    let mut merged: Vec<(i32, i32)> = Vec::new();
    let (mut cur_a, mut cur_b) = intervals[0];

    for &(a, b) in &intervals[1..] {
        if a <= cur_b.saturating_add(1) {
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
        writeln!(out, "{} {}", a, b).unwrap();
    }
}

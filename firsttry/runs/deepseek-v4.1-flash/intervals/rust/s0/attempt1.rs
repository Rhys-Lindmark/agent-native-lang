use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        let _ = writeln!(io::stdout(), "ERR");
        return;
    }

    let mut tokens = input.split_whitespace();
    let n_str = match tokens.next() {
        Some(s) => s,
        None => {
            let _ = writeln!(io::stdout(), "ERR");
            return;
        }
    };
    let n: usize = match n_str.parse() {
        Ok(v) => v,
        Err(_) => {
            let _ = writeln!(io::stdout(), "ERR");
            return;
        }
    };

    let mut intervals: Vec<(i64, i64)> = Vec::with_capacity(n);
    for _ in 0..n {
        let a_str = match tokens.next() {
            Some(s) => s,
            None => {
                let _ = writeln!(io::stdout(), "ERR");
                return;
            }
        };
        let b_str = match tokens.next() {
            Some(s) => s,
            None => {
                let _ = writeln!(io::stdout(), "ERR");
                return;
            }
        };
        let a: i64 = match a_str.parse() {
            Ok(v) => v,
            Err(_) => {
                let _ = writeln!(io::stdout(), "ERR");
                return;
            }
        };
        let b: i64 = match b_str.parse() {
            Ok(v) => v,
            Err(_) => {
                let _ = writeln!(io::stdout(), "ERR");
                return;
            }
        };
        intervals.push((a, b));
    }

    if n == 0 {
        return;
    }

    intervals.sort_unstable_by(|x, y| x.0.cmp(&y.0).then(x.1.cmp(&y.1)));

    let mut merged: Vec<(i64, i64)> = Vec::new();
    let (mut cur_a, mut cur_b) = intervals[0];

    for &(a, b) in intervals.iter().skip(1) {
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
        let _ = writeln!(out, "{} {}", a, b);
    }
}

use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut total: i128 = 0;
    let mut prefix: i128 = 0;
    let mut max_prefix: i128 = 0;

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let x: i128 = trimmed.parse().expect("invalid integer");
        total += x;
        prefix += x;
        if prefix > max_prefix {
            max_prefix = prefix;
        }
    }

    let stdout = io::stdout();
    let mut out = stdout.lock();
    writeln!(out, "{}", total).unwrap();
    writeln!(out, "{}", max_prefix).unwrap();
}

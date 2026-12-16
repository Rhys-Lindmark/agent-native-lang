use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut sum: i128 = 0;
    let mut max_prefix: i128 = 0;
    let mut current: i128 = 0;

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let x: i128 = trimmed.parse().unwrap();
        sum += x;
        current += x;
        if current > max_prefix {
            max_prefix = current;
        }
    }

    println!("{}", sum);
    println!("{}", max_prefix);
}

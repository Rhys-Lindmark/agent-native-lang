use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut total: i128 = 0;
    let mut prefix: i128 = 0;
    let mut max_prefix: i128 = 0;

    for line in input.lines() {
        let t = line.trim();
        if t.is_empty() {
            continue;
        }
        let x: i128 = t.parse().unwrap();
        total += x;
        prefix += x;
        if prefix > max_prefix {
            max_prefix = prefix;
        }
    }

    println!("{}", total);
    println!("{}", max_prefix);
}

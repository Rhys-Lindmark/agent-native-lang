use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut reader = stdin.lock();

    let mut total = BigInt::new();
    let mut max_prefix = BigInt::new();
    let mut current_prefix = BigInt::new();

    loop {
        let mut line = String::new();
        match reader.read_line(&mut line) {
            Ok(0) => break, // EOF
            Ok(_) => {
                let trimmed = line.trim();
                if trimmed.is_empty() {
                    continue;
                }
                match trimmed.parse::<i64>() {
                    Ok(num) => {
                        total.add(num);
                        current_prefix.add(num);
                        if current_prefix > max_prefix {
                            max_prefix = current_prefix.clone();
                        }
                    }
                    Err(_) => {
                        eprintln!("ERR");
                        std::process::exit(1);
                    }
                }
            }
            Err(_) => {
                eprintln!("ERR");
                std::process::exit(1);
            }
        }
    }

    println!("{}", total);
    println!("{}", max_prefix);
}

/// A simple big integer implementation for integers in the range [-10^18, 10^18]
/// that can handle sums up to 10^23 (100000 * 10^18)
#[derive(Clone, PartialEq, Eq, PartialOrd, Ord)]
struct BigInt {
    value: i128,
}

impl BigInt {
    fn new() -> Self {
        BigInt { value: 0 }
    }

    fn add(&mut self, other: i64) {
        self.value += other as i128;
    }
}

impl std::fmt::Display for BigInt {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}", self.value)
    }
}

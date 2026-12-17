use std::io::{self, BufRead};

fn gcd(a: i64, b: i64) -> i64 {
    let mut a = a.abs();
    let mut b = b.abs();
    while b != 0 {
        a %= b;
        std::mem::swap(&mut a, &mut b);
    }
    a
}

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();
    let mut lines = reader.lines();
    
    let mut numbers: Vec<i64> = Vec::with_capacity(100000);
    let mut line_count = 0;

    while let Some(line_result) = lines.next() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => {
                // In case of IO error, we treat it as invalid input
                println!("ERR {}", line_count + 1);
                return;
            }
        };
        line_count += 1;

        if line.is_empty() {
            continue;
        }

        // Validate format: optional '-' followed by one or more digits
        let bytes = line.as_bytes();
        let mut start = 0;
        if bytes[0] == b'-' {
            start = 1;
            if bytes.len() == 1 {
                println!("ERR {}", line_count);
                return;
            }
        }

        for &b in &bytes[start..] {
            if !b.is_ascii_digit() {
                println!("ERR {}", line_count);
                return;
            }
        }

        // Parse integer and check range
        match line.parse::<i64>() {
            Ok(v) if v >= -1_000_000_000 && v <= 1_000_000_000 => {
                numbers.push(v);
            }
            _ => {
                println!("ERR {}", line_count);
                return;
            }
        }
    }

    if numbers.is_empty() {
        println!("EMPTY");
        return;
    }

    numbers.sort_unstable();

    let count = numbers.len() as i64;
    let sum: i64 = numbers.iter().sum();
    let min = numbers[0];
    let max = numbers[numbers.len() - 1];
    let median = numbers[(numbers.len() - 1) / 2];

    // Reduced fraction for mean: sum / count
    let common = gcd(sum, count);
    let p = sum / common;
    let q = count / common;
    
    // Ensure q is positive (count is always > 0)
    let (final_p, final_q) = if q < 0 {
        (-p, -q)
    } else {
        (p, q)
    };

    println!("sum {}", sum);
    println!("min {} max {}", min, max);
    println!("median {}", median);
    println!("mean {}/{}", final_p, final_q);
}

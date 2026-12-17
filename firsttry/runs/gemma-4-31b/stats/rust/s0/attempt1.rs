use std::io::{self, BufRead};

fn gcd(a: i128, b: i128) -> i128 {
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
    let mut numbers: Vec<i64> = Vec::with_capacity(100000);
    let mut line_count = 0;

    for line_result in reader.lines() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => {
                // This case is unlikely given the constraints, but we treat it as invalid
                println!("ERR {}", line_count + 1);
                return;
            }
        };
        line_count += 1;

        if line.is_empty() {
            continue;
        }

        // Validate: Optional '-', then one or more digits, nothing else.
        let bytes = line.as_bytes();
        let mut start = 0;
        if bytes[0] == b'-' {
            start = 1;
            if bytes.len() == 1 {
                println!("ERR {}", line_count);
                return;
            }
        }

        for i in start..bytes.len() {
            if !bytes[i].is_ascii_digit() {
                println!("ERR {}", line_count);
                return;
            }
        }

        // Parse and range check
        match line.parse::<i64>() {
            Ok(v) if v >= -1000000000 && v <= 1000000000 => {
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
    let sum: i128 = numbers.iter().map(|&x| x as i128).sum();
    let min = numbers[0];
    let max = numbers[numbers.len() - 1];
    let median = numbers[((count - 1) / 2) as usize];

    // Reduced fraction for mean: sum / count
    let common = gcd(sum, count as i128);
    let p = sum / common;
    let q = (count as i128) / common;
    
    // Ensure q is positive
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

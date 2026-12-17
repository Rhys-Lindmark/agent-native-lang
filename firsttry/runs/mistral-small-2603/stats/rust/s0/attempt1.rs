use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let mut numbers = Vec::new();
    let mut line_num = 0;

    while let Some(Ok(line)) = lines.next() {
        line_num += 1;

        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let (sign, digits) = if trimmed.starts_with('-') {
            if trimmed.len() == 1 {
                print!("ERR {}", line_num);
                return;
            }
            (true, &trimmed[1..])
        } else {
            (false, trimmed)
        };

        if digits.is_empty() || !digits.chars().all(|c| c.is_ascii_digit()) {
            print!("ERR {}", line_num);
            return;
        }

        let num_str = if sign { "-" } else { "" };
        let num_str = num_str.to_owned() + digits;

        match num_str.parse::<i64>() {
            Ok(num) if num >= -1_000_000_000 && num <= 1_000_000_000 => {
                numbers.push(num);
            }
            _ => {
                print!("ERR {}", line_num);
                return;
            }
        }
    }

    if numbers.is_empty() {
        println!("EMPTY");
        return;
    }

    numbers.sort();

    let sum: i64 = numbers.iter().sum();
    let min = numbers[0];
    let max = numbers[numbers.len() - 1];
    let count = numbers.len();
    let median_index = (count - 1) / 2;
    let median = numbers[median_index];

    let total = sum as i128;
    let count = count as i128;
    let gcd = greatest_common_divisor(total.abs(), count);
    let p = total / gcd;
    let q = count / gcd;

    println!("sum {}", sum);
    println!("min {} max {}", min, max);
    println!("median {}", median);
    println!("mean {}/{}", p, q);
}

fn greatest_common_divisor(mut a: i128, mut b: i128) -> i128 {
    while b != 0 {
        let temp = b;
        b = a % b;
        a = temp;
    }
    a
}

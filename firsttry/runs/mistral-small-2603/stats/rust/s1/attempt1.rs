use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let mut numbers = Vec::new();
    let mut error_line = 0;
    let mut line_num = 0;

    while let Some(Ok(line)) = lines.next() {
        line_num += 1;

        if line.trim().is_empty() {
            continue;
        }

        let (neg, digits) = if line.starts_with('-') {
            (true, &line[1..])
        } else {
            (false, line.as_str())
        };

        if digits.is_empty() || !digits.chars().all(|c| c.is_ascii_digit()) {
            error_line = line_num;
            break;
        }

        let num_str = if neg { "-" } else { "" };
        let num_str = num_str.to_string() + digits;

        if let Ok(num) = num_str.parse::<i128>() {
            if num < -1000000000 || num > 1000000000 {
                error_line = line_num;
                break;
            }
            numbers.push(num);
        } else {
            error_line = line_num;
            break;
        }
    }

    if error_line > 0 {
        println!("ERR {}", error_line);
        return;
    }

    if numbers.is_empty() {
        println!("EMPTY");
        return;
    }

    numbers.sort();

    let sum: i128 = numbers.iter().sum();
    let min = numbers[0];
    let max = numbers[numbers.len() - 1];
    let median = numbers[(numbers.len() - 1) / 2];

    let mean_p = sum;
    let mean_q = numbers.len() as i128;

    let gcd = greatest_common_divisor(mean_p.abs() as u128, mean_q as u128) as i128;
    let reduced_p = mean_p / gcd;
    let reduced_q = mean_q / gcd;

    println!("sum {}", sum);
    println!("min {} max {}", min, max);
    println!("median {}", median);
    println!("mean {}/{}", reduced_p, reduced_q);
}

fn greatest_common_divisor(mut a: u128, mut b: u128) -> u128 {
    while b != 0 {
        let temp = b;
        b = a % b;
        a = temp;
    }
    a
}

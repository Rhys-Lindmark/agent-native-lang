use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines: Vec<String> = Vec::new();
    
    for line in stdin.lock().lines() {
        match line {
            Ok(l) => lines.push(l),
            Err(_) => break,
        }
    }
    
    // Process each line to check validity and collect integers
    let mut numbers: Vec<i64> = Vec::new();
    let mut err_line: Option<usize> = None;
    
    for (idx, line) in lines.iter().enumerate() {
        let line_num = idx + 1; // 1-based
        
        if line.is_empty() {
            continue;
        }
        
        // Check if the line is a valid integer representation
        let s = line.as_str();
        
        // Must be optional '-' followed by one or more digits
        if !is_valid_integer_string(s) {
            err_line = Some(line_num);
            break;
        }
        
        // Parse the value
        let val: i64 = match s.parse::<i64>() {
            Ok(v) => v,
            Err(_) => {
                // This shouldn't happen if is_valid_integer_string is correct,
                // but just in case of overflow beyond i64 range
                err_line = Some(line_num);
                break;
            }
        };
        
        // Check range: -1000000000 <= val <= 1000000000
        if val < -1000000000 || val > 1000000000 {
            err_line = Some(line_num);
            break;
        }
        
        numbers.push(val);
    }
    
    if let Some(n) = err_line {
        println!("ERR {}", n);
        return;
    }
    
    if numbers.is_empty() {
        println!("EMPTY");
        return;
    }
    
    let count = numbers.len();
    let sum: i64 = numbers.iter().sum();
    
    let mut sorted = numbers.clone();
    sorted.sort_unstable();
    
    let min_val = sorted[0];
    let max_val = sorted[count - 1];
    
    // Lower median: index (count - 1) / 2
    let median_idx = (count - 1) / 2;
    let median_val = sorted[median_idx];
    
    // Mean as reduced fraction sum/count
    // sum can be negative, count is positive
    let p = sum;
    let q = count as i64;
    
    // Reduce the fraction
    let g = gcd(abs(p), abs(q));
    let rp = p / g;
    let rq = q / g;
    
    // Ensure sign goes on numerator, denominator >= 1
    // Since q was positive and we divided by positive gcd, rq is positive.
    // If rp is negative, that's fine. If rp is 0, rq should be 1.
    // Actually if p == 0, then rp = 0, rq = q/g where g = gcd(0, q) = q, so rq = 1. Good.
    
    println!("sum {}", sum);
    println!("min {} max {}", min_val, max_val);
    println!("median {}", median_val);
    println!("mean {}/{}", rp, rq);
}

fn is_valid_integer_string(s: &str) -> bool {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return false;
    }
    
    let start = if bytes[0] == b'-' { 1 } else { 0 };
    
    if start >= bytes.len() {
        return false;
    }
    
    for &b in &bytes[start..] {
        if !b.is_ascii_digit() {
            return false;
        }
    }
    
    true
}

fn abs(x: i64) -> i64 {
    if x < 0 { -x } else { x }
}

fn gcd(mut a: i64, mut b: i64) -> i64 {
    while b != 0 {
        let t = b;
        b = a % b;
        a = t;
    }
    a
}

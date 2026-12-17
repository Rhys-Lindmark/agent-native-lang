use std::io::{self, Read};

fn parse_line(line: &str) -> Option<i64> {
    // Empty line is valid (skip it), but this function returns None for empty? 
    // No, the task says "A line is either empty (skip it) or exactly ...".
    // So empty lines are valid and skipped. Non-empty lines must match the pattern.
    if line.is_empty() {
        return Some(0); // Placeholder to indicate valid but skip? Better handle outside.
    }
    
    let bytes = line.as_bytes();
    let mut start = 0;
    let mut negative = false;
    
    if bytes[0] == b'-' {
        negative = true;
        start = 1;
    }
    
    if start >= bytes.len() {
        return None; // "-" alone is invalid
    }
    
    // Check all remaining chars are digits
    for &b in &bytes[start..] {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    
    // Parse the number part
    let num_str = &line[start..];
    // We need to check range -1000000000 <= v <= 1000000000
    // Leading zeros are allowed.
    
    // Convert to i64 manually to avoid issues with huge strings that overflow even before parsing
    // But we know max value is 1e9, so at most 10 digits plus sign.
    // If more than 10 digits (excluding leading zeros?), it might be out of range.
    
    let mut val: i64 = 0;
    for &b in &bytes[start..] {
        let digit = (b - b'0') as i64;
        val = val * 10 + digit;
        if val > 1000000000 {
            return None;
        }
    }
    
    if negative {
        val = -val;
    }
    
    if val < -1000000000 || val > 1000000000 {
        return None;
    }
    
    Some(val)
}

fn gcd(mut a: i64, mut b: i64) -> i64 {
    if a < 0 { a = -a; }
    if b < 0 { b = -b; }
    while b != 0 {
        let t = b;
        b = a % b;
        a = t;
    }
    a
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    
    let lines: Vec<&str> = input.split('\n').collect();
    
    let mut numbers: Vec<i64> = Vec::new();
    let mut err_line = 0;
    
    for (i, line) in lines.iter().enumerate() {
        let line_num = i + 1; // 1-based
        
        if line.is_empty() {
            continue;
        }
        
        match parse_line(line) {
            Some(v) => numbers.push(v),
            None => {
                err_line = line_num;
                break;
            }
        }
    }
    
    if err_line > 0 {
        println!("ERR {}", err_line);
        return;
    }
    
    if numbers.is_empty() {
        println!("EMPTY");
        return;
    }
    
    let count = numbers.len();
    let sum: i64 = numbers.iter().sum();
    
    let mut sorted = numbers.clone();
    sorted.sort();
    
    let min = sorted[0];
    let max = sorted[count - 1];
    let median_idx = (count - 1) / 2;
    let median = sorted[median_idx];
    
    // Mean as reduced fraction p/q where q >= 1
    // mean = sum / count
    let mut p = sum;
    let mut q = count as i64;
    
    // Ensure q >= 1
    if q < 0 {
        p = -p;
        q = -q;
    }
    
    // Reduce
    let g = gcd(p.abs(), q);
    if g > 0 {
        p /= g;
        q /= g;
    }
    
    // Handle case where p is 0: ensure q is 1
    if p == 0 {
        q = 1;
    }
    
    println!("sum {}", sum);
    println!("min {} max {}", min, max);
    println!("median {}", median);
    println!("mean {}/{}", p, q);
}

use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split(' ').collect();
        if parts.len() != 3 {
            println!("ERR");
            continue;
        }

        // Parse F and T
        let f_res = parse_base(parts[0]);
        let t_res = parse_base(parts[1]);

        if f_res.is_err() || t_res.is_err() {
            println!("ERR");
            continue;
        }

        let f = f_res.unwrap();
        let t = t_res.unwrap();

        // Parse D from base F to u128 to check for 2^64 overflow
        match parse_digit_string(parts[2], f) {
            Ok(val) => {
                if val >= 18446744073709551616u128 {
                    println!("OVERFLOW");
                } else {
                    println!("{}", to_base(val as u64, t));
                }
            }
            Err(e) => {
                // If it's a digit error, print ERR. 
                // If it's overflow beyond u128, it's definitely >= 2^64.
                if e == "DIGIT" {
                    println!("ERR");
                } else {
                    println!("OVERFLOW");
                }
            }
        }
    }
}

fn parse_base(s: &str) -> Result<u32, ()> {
    if s.is_empty() { return Err(()); }
    // No leading zeros unless the string is just "0"
    if s.len() > 1 && s.starts_with('0') { return Err(()); }
    // No signs
    if s.starts_with('-') || s.starts_with('+') { return Err(()); }
    
    match s.parse::<u32>() {
        Ok(n) if n >= 2 && n <= 36 => Ok(n),
        _ => Err(()),
    }
}

fn parse_digit_string(s: &str, base: u32) -> Result<u128, &'static str> {
    if s.is_empty() { return Err("DIGIT"); }
    let mut acc: u128 = 0;
    let b = base as u128;

    for c in s.chars() {
        let digit = match c {
            '0'..='9' => (c as u32 - '0' as u32) as u128,
            'a'..='z' => (c as u32 - 'a' as u32 + 10) as u128,
            'A'..='Z' => (c as u32 - 'A' as u32 + 10) as u128,
            _ => return Err("DIGIT"),
        };

        if digit >= b {
            return Err("DIGIT");
        }

        // Check for overflow of u128
        match acc.checked_mul(b) {
            Some(res) => {
                match res.checked_add(digit) {
                    Some(final_val) => acc = final_val,
                    None => return Err("OVERFLOW"),
                }
            }
            None => return Err("OVERFLOW"),
        }
    }
    Ok(acc)
}

fn to_base(mut n: u64, base: u32) -> String {
    if n == 0 {
        return "0".to_string();
    }
    let mut result = String::new();
    let b = base as u64;
    while n > 0 {
        let rem = (n % b) as u32;
        let char = if rem < 10 {
            (b'0' + rem as u8) as char
        } else {
            (b'a' + (rem - 10) as u8) as char
        };
        result.push(char);
        n /= b;
    }
    result.chars().rev().collect()
}

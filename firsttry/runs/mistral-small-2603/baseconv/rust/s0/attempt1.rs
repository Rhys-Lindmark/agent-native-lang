use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(line) => line,
            Err(_) => continue,
        };

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() != 3 {
            println!("ERR");
            continue;
        }

        let (f_str, t_str, d_str) = (parts[0], parts[1], parts[2]);

        // Parse F and T
        let f = match f_str.parse::<u32>() {
            Ok(f) if (2..=36).contains(&f) => f,
            _ => {
                println!("ERR");
                continue;
            }
        };

        let t = match t_str.parse::<u32>() {
            Ok(t) if (2..=36).contains(&t) => t,
            _ => {
                println!("ERR");
                continue;
            }
        };

        // Validate and convert D
        let mut value = 0u64;
        let mut overflow = false;

        for c in d_str.chars() {
            let digit = match c.to_ascii_lowercase() {
                '0'..='9' => c as u64 - '0' as u64,
                'a'..='z' => c as u64 - 'a' as u64 + 10,
                _ => {
                    println!("ERR");
                    overflow = true;
                    break;
                }
            };

            if digit >= f as u64 {
                println!("ERR");
                overflow = true;
                break;
            }

            match value.checked_mul(f as u64) {
                Some(v) => match v.checked_add(digit) {
                    Some(v) => value = v,
                    None => {
                        println!("OVERFLOW");
                        overflow = true;
                        break;
                    }
                },
                None => {
                    println!("OVERFLOW");
                    overflow = true;
                    break;
                }
            }
        }

        if overflow {
            continue;
        }

        // Convert to base T
        if value == 0 {
            println!("0");
            continue;
        }

        let mut result = String::new();
        let mut n = value;

        while n > 0 {
            let digit = (n % t as u64) as u32;
            let c = if digit < 10 {
                (b'0' + digit as u8) as char
            } else {
                (b'a' + (digit - 10) as u8) as char
            };
            result.insert(0, c);
            n /= t as u64;
        }

        println!("{}", result);
    }
}

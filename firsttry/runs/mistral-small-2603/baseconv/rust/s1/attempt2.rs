#![allow(clippy::unnecessary_wraps)]
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(line) => line,
            Err(_) => {
                println!("ERR");
                continue;
            }
        };

        let tokens: Vec<&str> = line.split(' ').collect();
        if tokens.len() != 3 {
            println!("ERR");
            continue;
        }

        let f = match tokens[0].parse::<u32>() {
            Ok(f) if (2..=36).contains(&f) => f,
            _ => {
                println!("ERR");
                continue;
            }
        };

        let t = match tokens[1].parse::<u32>() {
            Ok(t) if (2..=36).contains(&t) => t,
            _ => {
                println!("ERR");
                continue;
            }
        };

        let d_str = tokens[2];
        let mut num = 0u64;
        let mut overflow = false;
        let mut invalid = false;

        for c in d_str.chars() {
            let digit = match c.to_ascii_lowercase() {
                '0'..='9' => c as u64 - '0' as u64,
                'a'..='z' => c as u64 - 'a' as u64 + 10,
                _ => {
                    invalid = true;
                    break;
                }
            };

            if digit >= f as u64 {
                invalid = true;
                break;
            }

            match num.checked_mul(f as u64) {
                Some(n) => num = n,
                None => {
                    overflow = true;
                    break;
                }
            }
            match num.checked_add(digit) {
                Some(n) => num = n,
                None => {
                    overflow = true;
                    break;
                }
            }
        }

        if invalid {
            println!("ERR");
            continue;
        }

        if overflow {
            println!("OVERFLOW");
            continue;
        }

        if num == 0 {
            println!("0");
            continue;
        }

        let mut output = String::new();
        let mut n = num;
        while n > 0 {
            let digit = (n % t as u64) as u8;
            let c = if digit < 10 {
                b'0' + digit
            } else {
                b'a' + digit - 10
            };
            output.push(c as char);
            n /= t as u64;
        }
        println!("{}", output.chars().rev().collect::<String>());
    }
}

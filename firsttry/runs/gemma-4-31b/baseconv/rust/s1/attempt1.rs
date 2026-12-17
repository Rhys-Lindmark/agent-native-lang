use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();

    for line in reader.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim().is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() != 3 {
            println!("ERR");
            continue;
        }

        let f_res = parse_base(parts[0]);
        let t_res = parse_base(parts[1]);

        if f_res.is_err() || t_res.is_err() {
            println!("ERR");
            continue;
        }

        let f = f_res.unwrap();
        let t = t_res.unwrap();

        match parse_value(parts[2], f) {
            Ok(val) => {
                println!("{}", format_value(val, t));
            }
            Err(e) => println!("{}", e),
        }
    }
}

fn parse_base(s: &str) -> Result<u32, ()> {
    if s.is_empty() || (s.len() > 1 && s.starts_with('0')) || s.starts_with('-') || s.starts_with('+') {
        return Err(());
    }
    let n = s.parse::<u32>().map_err(|_| ())?;
    if n >= 2 && n <= 36 {
        Ok(n)
    } else {
        Err(())
    }
}

fn parse_value(s: &str, base: u32) -> Result<u64, &str> {
    if s.is_empty() {
        return Err("ERR");
    }
    let mut acc: u128 = 0;
    let base_u128 = base as u128;

    for c in s.chars() {
        let digit = match c {
            '0'..='9' => (c as u32) - ('0' as u32),
            'a'..='z' => (c as u32) - ('a' as u32) + 10,
            'A'..='Z' => (c as u32) - ('A' as u32) + 10,
            _ => return Err("ERR"),
        };

        if digit >= base {
            return Err("ERR");
        }
        
        acc = acc * base_u128 + (digit as u128);
        
        if acc >= 18446744073709551616 { // 2^64
            // We must continue checking for invalid digits to ensure ERR takes precedence
            // However, the prompt says "If any digit of D is invalid, print ERR even if the value would be 2^64 or more."
            // So we keep processing to check for invalid characters, but mark that we overflowed.
        }
    }

    if acc >= 18446744073709551616 {
        Err("OVERFLOW")
    } else {
        Ok(acc as u64)
    }
}

fn format_value(mut val: u64, base: u32) -> String {
    if val == 0 {
        return "0".to_string();
    }
    let mut result = String::new();
    let base_u64 = base as u64;
    while val > 0 {
        let rem = (val % base_u64) as u8;
        let c = if rem < 10 {
            (b'0' + rem) as char
        } else {
            (b'a' + rem - 10) as char
        };
        result.push(c);
        val /= base_u64;
    }
    result.chars().rev().collect()
}

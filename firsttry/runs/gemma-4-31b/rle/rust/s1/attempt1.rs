use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let handle = stdin.lock();

    for line in handle.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };

        let trimmed = line.trim_end_matches('\n').trim_end_matches('\r');
        if trimmed.is_empty() {
            continue;
        }

        if trimmed.starts_with('E ') {
            let s = &trimmed[2..];
            println!("{}", encode(s));
        } else if trimmed.starts_with('D ') {
            let s = &trimmed[2..];
            match decode(s) {
                Ok(res) => println!("{}", res),
                Err(_) => println!("ERR"),
            }
        }
    }
}

fn encode(s: &str) -> String {
    if s.is_empty() {
        return String::new();
    }

    let mut result = String::with_capacity(s.len());
    let chars: Vec<char> = s.chars().collect();
    let mut i = 0;

    while i < chars.len() {
        let current_char = chars[i];
        let mut count = 0;
        while i < chars.len() && chars[i] == current_char {
            count += 1;
            i += 1;
        }
        result.push_str(&count.to_string());
        result.push(current_char);
    }
    result
}

fn decode(s: &str) -> Result<String, ()> {
    if s.is_empty() {
        return Ok(String::new());
    }

    let mut result = String::new();
    let chars: Vec<char> = s.chars().collect();
    let mut i = 0;

    while i < chars.len() {
        // Read count
        if !chars[i].is_digit(10) {
            return Err(());
        }
        
        // Leading zero check
        if chars[i] == '0' {
            return Err(());
        }

        let mut count_str = String::new();
        while i < chars.len() && chars[i].is_digit(10) {
            count_str.push(chars[i]);
            i += 1;
        }

        let count: usize = match count_str.parse() {
            Ok(n) => n,
            Err(_) => return Err(()),
        };

        // Read character
        if i >= chars.len() {
            return Err(());
        }
        
        let c = chars[i];
        if !((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) {
            return Err(());
        }
        
        for _ in 0..count {
            result.push(c);
        }
        i += 1;
    }

    Ok(result)
}

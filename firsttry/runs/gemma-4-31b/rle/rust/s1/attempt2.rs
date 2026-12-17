use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let handle = stdin.lock();

    for line in handle.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };

        // Remove trailing newline/carriage return characters
        let trimmed = line.trim_end_matches('\n').trim_end_matches('\r');
        if trimmed.is_empty() {
            continue;
        }

        if trimmed.starts_with("E ") {
            let s = &trimmed[2..];
            println!("{}", encode(s));
        } else if trimmed.starts_with("D ") {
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
        // Read count: must start with a digit
        if !chars[i].is_digit(10) {
            return Err(());
        }
        
        // No leading zeros allowed
        if chars[i] == '0' {
            return Err(());
        }

        let mut count_val: usize = 0;
        while i < chars.len() && chars[i].is_digit(10) {
            let digit = chars[i].to_digit(10).unwrap() as usize;
            count_val = count_val * 10 + digit;
            i += 1;
        }

        // The count must be followed by a letter
        if i >= chars.len() {
            return Err(());
        }
        
        let c = chars[i];
        if !((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) {
            return Err(());
        }
        
        // Append the character 'count' times
        for _ in 0..count_val {
            result.push(c);
        }
        i += 1;
    }

    Ok(result)
}

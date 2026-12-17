use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();

    for line_result in reader.lines() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => break,
        };

        if line.is_empty() {
            continue;
        }

        let mut parts = line.splitn(2, ' ');
        let command = match parts.next() {
            Some(c) => c,
            None => continue,
        };
        let s = parts.next().unwrap_or("");

        match command {
            "E" => {
                println!("{}", encode(s));
            }
            "D" => {
                match decode(s) {
                    Ok(res) => println!("{}", res),
                    Err(_) => println!("ERR"),
                }
            }
            _ => {}
        }
    }
}

fn encode(s: &str) -> String {
    if s.is_empty() {
        return String::new();
    }

    let mut result = String::new();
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
        // Count must start with a digit
        if !chars[i].is_ascii_digit() {
            return Err(());
        }

        // No leading zeros allowed for counts >= 1
        if chars[i] == '0' {
            return Err(());
        }

        let mut num_str = String::new();
        while i < chars.len() && chars[i].is_ascii_digit() {
            num_str.push(chars[i]);
            i += 1;
        }

        // After digits, there must be a letter
        if i >= chars.len() || !chars[i].is_ascii_alphabetic() {
            return Err(());
        }

        let count: usize = num_str.parse().map_err(|_| ())?;
        let letter = chars[i];
        
        for _ in 0..count {
            result.push(letter);
        }
        i += 1;
    }

    Ok(result)
}

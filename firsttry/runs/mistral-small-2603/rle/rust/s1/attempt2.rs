use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    while let Some(Ok(line)) = lines.next() {
        if line.is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.splitn(2, ' ').collect();
        if parts.len() != 2 {
            continue;
        }

        let command = parts[0];
        let s = parts[1];

        match command {
            "E" => {
                let encoded = encode(s);
                println!("{}", encoded);
            }
            "D" => {
                let decoded = decode(s);
                match decoded {
                    Ok(result) => println!("{}", result),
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
    let mut chars = s.chars();
    let mut current_char = chars.next().unwrap();
    let mut count = 1;

    for c in chars {
        if c == current_char {
            count += 1;
        } else {
            result.push_str(&count.to_string());
            result.push(current_char);
            current_char = c;
            count = 1;
        }
    }

    result.push_str(&count.to_string());
    result.push(current_char);
    result
}

fn decode(s: &str) -> Result<String, ()> {
    let mut result = String::new();
    let mut chars = s.chars().peekable();

    while let Some(&c) = chars.peek() {
        if !c.is_ascii_digit() {
            return Err(());
        }

        let mut num_str = String::new();
        while let Some(&d) = chars.peek() {
            if d.is_ascii_digit() {
                num_str.push(d);
                chars.next();
            } else {
                break;
            }
        }

        if num_str.is_empty() || (num_str.starts_with('0') && num_str.len() > 1) {
            return Err(());
        }

        let count: usize = num_str.parse().map_err(|_| ())?;

        if let Some(&letter) = chars.peek() {
            if !letter.is_ascii_alphabetic() {
                return Err(());
            }
            let letter = chars.next().unwrap();
            result.extend(std::iter::repeat(letter).take(count));
        } else {
            return Err(());
        }
    }

    Ok(result)
}

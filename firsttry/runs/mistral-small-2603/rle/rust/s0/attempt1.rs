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
                match decode(s) {
                    Ok(decoded) => println!("{}", decoded),
                    Err(_) => println!("ERR"),
                }
            }
            _ => continue,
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
    if s.is_empty() {
        return Ok(String::new());
    }

    let mut result = String::new();
    let mut i = 0;

    while i < s.len() {
        let mut j = i;
        while j < s.len() && s.chars().nth(j).unwrap().is_ascii_digit() {
            j += 1;
        }

        if j == i {
            return Err(());
        }

        let count_str = &s[i..j];
        let count = match count_str.parse::<u32>() {
            Ok(n) if n >= 1 => n,
            _ => return Err(()),
        };

        if j >= s.len() {
            return Err(());
        }

        let char = s.chars().nth(j).unwrap();
        if !char.is_ascii_alphabetic() {
            return Err(());
        }

        result.push_str(&char.to_string().repeat(count as usize));
        i = j + 1;
    }

    Ok(result)
}

use std::io::{self, BufRead};

fn to_roman(mut num: u32) -> Option<String> {
    if num < 1 || num > 3999 {
        return None;
    }

    let symbols = [
        (1000, "M"),
        (900, "CM"),
        (500, "D"),
        (400, "CD"),
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    ];

    let mut result = String::new();
    for &(value, symbol) in &symbols {
        while num >= value {
            result.push_str(symbol);
            num -= value;
        }
    }
    Some(result)
}

fn from_roman(s: &str) -> Option<u32> {
    if s.is_empty() || s.len() > 15 {
        return None;
    }

    let roman = s.as_bytes();
    let mut total = 0;
    let mut prev_value = 0;

    for &c in roman.iter().rev() {
        let value = match c {
            b'I' => 1,
            b'V' => 5,
            b'X' => 10,
            b'L' => 50,
            b'C' => 100,
            b'D' => 500,
            b'M' => 1000,
            _ => return None,
        };

        if value < prev_value {
            total -= value;
        } else {
            total += value;
        }
        prev_value = value;
    }

    // Validate the numeral is in canonical form
    if to_roman(total) != Some(s.to_string()) {
        return None;
    }

    Some(total)
}

fn process_line(line: &str) -> String {
    let parts: Vec<&str> = line.split_whitespace().collect();
    if parts.is_empty() {
        return "ERR".to_string();
    }

    match parts[0] {
        "toroman" => {
            if parts.len() != 2 {
                return "ERR".to_string();
            }
            if let Ok(num) = parts[1].parse::<u32>() {
                if let Some(roman) = to_roman(num) {
                    return roman;
                }
            }
            "ERR".to_string()
        }
        "fromroman" => {
            if parts.len() != 2 {
                return "ERR".to_string();
            }
            if let Some(num) = from_roman(parts[1]) {
                return num.to_string();
            }
            "ERR".to_string()
        }
        "add" => {
            if parts.len() != 3 {
                return "ERR".to_string();
            }
            if let (Some(a), Some(b)) = (from_roman(parts[1]), from_roman(parts[2])) {
                if let Some(sum) = to_roman(a + b) {
                    return sum;
                }
            }
            "ERR".to_string()
        }
        _ => "ERR".to_string(),
    }
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap_or_default().trim().to_string();
        if !line.is_empty() {
            println!("{}", process_line(&line));
        }
    }
}

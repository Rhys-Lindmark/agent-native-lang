use std::io::{self, BufRead};

fn toroman(n: i32) -> Option<String> {
    if n < 1 || n > 3999 {
        return None;
    }
    let values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    let symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];
    let mut res = String::new();
    let mut remaining = n;
    for i in 0..values.len() {
        while remaining >= values[i] {
            res.push_str(symbols[i]);
            remaining -= values[i];
        }
    }
    Some(res)
}

fn fromroman(s: &str) -> Option<i32> {
    if s.is_empty() { return None; }
    
    let get_val = |c: char| match c {
        'I' => Some(1),
        'V' => Some(5),
        'X' => Some(10),
        'L' => Some(50),
        'C' => Some(100),
        'D' => Some(500),
        'M' => Some(1000),
        _ => None,
    };

    let mut total = 0;
    let mut prev_val = 0;
    let chars: Vec<char> = s.chars().collect();
    
    for &c in chars.iter().rev() {
        let val = get_val(c)?;
        if val >= prev_val {
            total += val;
        } else {
            total -= val;
        }
        prev_val = val;
    }

    if total < 1 || total > 3999 {
        return None;
    }

    // Canonical check: the result of toroman(total) must exactly match the input string
    if let Some(canonical) = toroman(total) {
        if canonical == s {
            return Some(total);
        }
    }
    None
}

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        
        let result = match parts.as_slice() {
            ["toroman", n_str] => {
                if n_str.starts_with('-') || n_str.starts_with('+') {
                    "ERR".to_string()
                } else if n_str.len() > 1 && n_str.starts_with('0') {
                    "ERR".to_string()
                } else if let Ok(n) = n_str.parse::<i32>() {
                    toroman(n).unwrap_or_else(|| "ERR".to_string())
                } else {
                    "ERR".to_string()
                }
            }
            ["fromroman", s_str] => {
                if let Some(val) = fromroman(s_str) {
                    val.to_string()
                } else {
                    "ERR".to_string()
                }
            }
            ["add", s_str, t_str] => {
                if let (Some(v1), Some(v2)) = (fromroman(s_str), fromroman(t_str)) {
                    let sum = v1 + v2;
                    toroman(sum).unwrap_or_else(|| "ERR".to_string())
                } else {
                    "ERR".to_string()
                }
            }
            _ => "ERR".to_string(),
        };
        println!("{}", result);
    }
}

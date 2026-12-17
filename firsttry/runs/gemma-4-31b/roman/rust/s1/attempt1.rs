use std::io::{self, BufRead};

fn to_roman(mut n: i32) -> Option<String> {
    if n < 1 || n > 3999 {
        return None;
    }
    let mapping = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ];
    let mut result = String::new();
    for &(val, sym) in &mapping {
        while n >= val {
            result.push_str(sym);
            n -= val;
        }
    }
    Some(result)
}

fn from_roman(s: &str) -> Option<i32> {
    if s.is_empty() { return None; }
    
    let mut total = 0;
    let mut prev_val = 0;
    let mut last_idx = 0;
    let chars: Vec<char> = s.chars().collect();
    
    // To validate "canonical" form, we check if the generated roman 
    // of the parsed value matches the input string exactly.
    let mut current_val = 0;
    let mut i = 0;
    while i < chars.len() {
        let val = match chars[i] {
            'I' => 1,
            'V' => 5,
            'X' => 10,
            'L' => 50,
            'C' => 100,
            'D' => 500,
            'M' => 1000,
            _ => return None,
        };
        
        let next_val = if i + 1 < chars.len() {
            match chars[i+1] {
                'I' => 1, 'V' => 5, 'X' => 10, 'L' => 50, 'C' => 100, 'D' => 500, 'M' => 1000,
                _ => 0,
            }
        } else { 0 };

        if next_val > val {
            current_val += next_val - val;
            i += 2;
        } else {
            current_val += val;
            i += 1;
        }
    }

    if current_val >= 1 && current_val <= 3999 {
        if let Some(canonical) = to_roman(current_val) {
            if canonical == s {
                return Some(current_val);
            }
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
        if trimmed.is_empty() { continue; }

        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        if parts.len() == 0 { continue; }

        match parts[0] {
            "toroman" => {
                if parts.len() == 2 {
                    // Validate no leading zero and no sign
                    let val_str = parts[1];
                    if val_str.chars().all(|c| c.is_ascii_digit()) && 
                       (!val_str.is_empty() && val_str.chars().next() != Some('0')) {
                        if let Ok(n) = val_str.parse::<i32>() {
                            if let Some(res) = to_roman(n) {
                                println!("{}", res);
                                continue;
                            }
                        }
                    }
                }
                println!("ERR");
            }
            "fromroman" => {
                if parts.len() == 2 {
                    if let Some(res) = from_roman(parts[1]) {
                        println!("{}", res);
                        continue;
                    }
                }
                println!("ERR");
            }
            "add" => {
                if parts.len() == 3 {
                    if let (Some(v1), Some(v2)) = (from_roman(parts[1]), from_roman(parts[2])) {
                        let sum = v1 + v2;
                        if let Some(res) = to_roman(sum) {
                            println!("{}", res);
                            continue;
                        }
                    }
                }
                println!("ERR");
            }
            _ => {
                println!("ERR");
            }
        }
    }
}

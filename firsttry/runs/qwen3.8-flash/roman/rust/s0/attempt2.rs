use std::io::{self, BufRead, Write};

fn to_roman(mut n: u32) -> Option<String> {
    if n == 0 || n > 3999 {
        return None;
    }
    let values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    let symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];
    let mut result = String::new();
    for i in 0..values.len() {
        while n >= values[i] {
            result.push_str(symbols[i]);
            n -= values[i];
        }
    }
    Some(result)
}

fn from_roman(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    
    // Check all characters are valid Roman numerals and uppercase
    for c in s.chars() {
        match c {
            'I' | 'V' | 'X' | 'L' | 'C' | 'D' | 'M' => {},
            _ => return None,
        }
    }
    
    let chars: Vec<char> = s.chars().collect();
    let len = chars.len();
    let mut value: u32 = 0;
    let mut i = 0;
    
    while i < len {
        let current = roman_char_value(chars[i])?;
        if i + 1 < len {
            let next = roman_char_value(chars[i + 1])?;
            if current < next {
                // Subtractive notation
                value += next - current;
                i += 2; // Skip both characters
            } else {
                value += current;
                i += 1;
            }
        } else {
            value += current;
            i += 1;
        }
    }
    
    if value == 0 || value > 3999 {
        return None;
    }
    
    // Verify canonical form: converting back should give the same string
    let canonical = to_roman(value)?;
    if canonical != s {
        return None;
    }
    
    Some(value)
}

fn roman_char_value(c: char) -> Option<u32> {
    match c {
        'I' => Some(1),
        'V' => Some(5),
        'X' => Some(10),
        'L' => Some(50),
        'C' => Some(100),
        'D' => Some(500),
        'M' => Some(1000),
        _ => None,
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut handle = stdout.lock();
    
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };
        
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        
        let tokens: Vec<&str> = trimmed.split(' ').filter(|t| !t.is_empty()).collect();
        
        if tokens.is_empty() {
            writeln!(handle, "ERR").unwrap();
            continue;
        }
        
        let command = tokens[0];
        
        match command {
            "toroman" => {
                if tokens.len() != 2 {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                let num_str = tokens[1];
                // Validate: no sign, no leading zero (except "0" itself which is invalid anyway)
                if num_str.is_empty() {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                if num_str.starts_with('-') || num_str.starts_with('+') {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                if num_str.len() > 1 && num_str.starts_with('0') {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                // All characters must be digits
                if !num_str.chars().all(|c| c.is_ascii_digit()) {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                
                let n: u32 = match num_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(handle, "ERR").unwrap();
                        continue;
                    }
                };
                
                match to_roman(n) {
                    Some(r) => writeln!(handle, "{}", r).unwrap(),
                    None => writeln!(handle, "ERR").unwrap(),
                }
            }
            "fromroman" => {
                if tokens.len() != 2 {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                let s = tokens[1];
                match from_roman(s) {
                    Some(v) => writeln!(handle, "{}", v).unwrap(),
                    None => writeln!(handle, "ERR").unwrap(),
                }
            }
            "add" => {
                if tokens.len() != 3 {
                    writeln!(handle, "ERR").unwrap();
                    continue;
                }
                let s1 = tokens[1];
                let s2 = tokens[2];
                
                let v1 = match from_roman(s1) {
                    Some(v) => v,
                    None => {
                        writeln!(handle, "ERR").unwrap();
                        continue;
                    }
                };
                let v2 = match from_roman(s2) {
                    Some(v) => v,
                    None => {
                        writeln!(handle, "ERR").unwrap();
                        continue;
                    }
                };
                
                let sum = v1 + v2;
                match to_roman(sum) {
                    Some(r) => writeln!(handle, "{}", r).unwrap(),
                    None => writeln!(handle, "ERR").unwrap(),
                }
            }
            _ => {
                writeln!(handle, "ERR").unwrap();
            }
        }
    }
}

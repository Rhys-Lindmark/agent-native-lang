use std::io::{self, Read, Write};

fn parse_digit(c: char) -> Option<u32> {
    match c {
        '0'..='9' => Some((c as u8 - b'0') as u32),
        'a'..='z' => Some((c as u8 - b'a' + 10) as u32),
        'A'..='Z' => Some((c as u8 - b'A' + 10) as u32),
        _ => None,
    }
}

fn is_valid_base_str(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    // Must be decimal digits only, no sign, no leading zeros unless it's "0" but bases are 2-36 so "0" is invalid anyway
    for (i, c) in s.chars().enumerate() {
        if !c.is_ascii_digit() {
            return false;
        }
        // No leading zeros: if length > 1 and first char is '0', invalid
        if i == 0 && c == '0' && s.len() > 1 {
            return false;
        }
    }
    let val: u32 = match s.parse() {
        Ok(v) => v,
        Err(_) => return false,
    };
    val >= 2 && val <= 36
}

fn convert_to_base(value: u64, base: u32) -> String {
    if value == 0 {
        return "0".to_string();
    }
    let mut result = Vec::new();
    let mut v = value;
    while v > 0 {
        let digit = (v % base as u64) as u32;
        let c = if digit < 10 {
            (b'0' + digit as u8) as char
        } else {
            (b'a' + (digit - 10) as u8) as char
        };
        result.push(c);
        v /= base as u64;
    }
    result.reverse();
    result.into_iter().collect()
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    
    let mut output = String::new();
    
    for line in input.lines() {
        if line.trim().is_empty() {
            continue;
        }
        
        let tokens: Vec<&str> = line.split(' ').collect();
        
        // Check exactly three tokens
        if tokens.len() != 3 {
            output.push_str("ERR\n");
            continue;
        }
        
        let f_str = tokens[0];
        let t_str = tokens[1];
        let d_str = tokens[2];
        
        // Validate F and T first
        if !is_valid_base_str(f_str) || !is_valid_base_str(t_str) {
            output.push_str("ERR\n");
            continue;
        }
        
        let from_base: u32 = f_str.parse().unwrap();
        let to_base: u32 = t_str.parse().unwrap();
        
        // D must be non-empty
        if d_str.is_empty() {
            output.push_str("ERR\n");
            continue;
        }
        
        // Parse D in base from_base, checking for overflow at each step
        let mut value: u64 = 0;
        let mut overflow = false;
        let mut err = false;
        
        for c in d_str.chars() {
            let digit = match parse_digit(c) {
                Some(d) => d,
                None => {
                    err = true;
                    break;
                }
            };
            
            if digit >= from_base {
                err = true;
                break;
            }
            
            // Check if value * from_base would overflow u64
            // We need to check: value > (u64::MAX - digit) / from_base
            // Or equivalently: value * from_base + digit > u64::MAX
            
            if from_base == 0 {
                // Should not happen since we validated bases are 2-36
                err = true;
                break;
            }
            
            let max_before_mult = u64::MAX / from_base as u64;
            if value > max_before_mult {
                overflow = true;
                break;
            }
            let multiplied = value * from_base as u64;
            if multiplied > u64::MAX - digit as u64 {
                overflow = true;
                break;
            }
            value = multiplied + digit as u64;
        }
        
        if err {
            output.push_str("ERR\n");
            continue;
        }
        
        if overflow {
            output.push_str("OVERFLOW\n");
            continue;
        }
        
        // Convert value to base to_base
        let result = convert_to_base(value, to_base);
        output.push_str(&result);
        output.push('\n');
    }
    
    io::stdout().write_all(output.as_bytes()).unwrap();
}

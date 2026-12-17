use std::io::{self, Read};

fn to_roman(mut n: u32) -> String {
    let values = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
    let symbols = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];
    let mut result = String::new();
    for i in 0..values.len() {
        while n >= values[i] {
            result.push_str(symbols[i]);
            n -= values[i];
        }
    }
    result
}

fn from_roman(s: &str) -> Option<u32> {
    if s.is_empty() {
        return None;
    }
    
    // Check all characters are valid Roman numerals (uppercase only)
    for c in s.chars() {
        match c {
            'I' | 'V' | 'X' | 'L' | 'C' | 'D' | 'M' => {}
            _ => return None,
        }
    }
    
    let chars: Vec<char> = s.chars().collect();
    let len = chars.len();
    
    // Validate canonical form by checking subtractive pairs and repetition rules
    // We'll parse it first, then verify that re-converting gives the same string
    
    // Parse the value
    let mut total: u32 = 0;
    let mut i = 0;
    while i < len {
        let val = char_value(chars[i]);
        
        // Check for subtractive notation
        if i + 1 < len {
            let next_val = char_value(chars[i + 1]);
            if next_val > val {
                // This is a subtractive pair like IV, IX, XL, XC, CD, CM
                // Verify it's a valid subtractive pair
                if !is_valid_subtractive_pair(val, next_val) {
                    return None;
                }
                total += next_val - val;
                i += 2;
                continue;
            }
        }
        
        total += val;
        i += 1;
    }
    
    // Now verify that this is the canonical representation
    // Convert back to roman and check it matches
    if total == 0 || total > 3999 {
        return None;
    }
    
    let canonical = to_roman(total);
    if canonical != s {
        return None;
    }
    
    Some(total)
}

fn char_value(c: char) -> u32 {
    match c {
        'I' => 1,
        'V' => 5,
        'X' => 10,
        'L' => 50,
        'C' => 100,
        'D' => 500,
        'M' => 1000,
        _ => 0,
    }
}

fn is_valid_subtractive_pair(smaller: u32, larger: u32) -> bool {
    // Valid subtractive pairs: I before V or X, X before L or C, C before D or M
    match smaller {
        1 => larger == 5 || larger == 10,   // IV, IX
        10 => larger == 50 || larger == 100, // XL, XC
        100 => larger == 500 || larger == 1000, // CD, CM
        _ => false,
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    
    let mut output = String::new();
    
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        
        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        
        if parts.len() < 2 {
            output.push_str("ERR\n");
            continue;
        }
        
        let command = parts[0];
        
        match command {
            "toroman" => {
                if parts.len() != 2 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let num_str = parts[1];
                
                // Check for invalid format: no sign, no leading zero (except "0" itself which is out of range anyway)
                if num_str.is_empty() {
                    output.push_str("ERR\n");
                    continue;
                }
                
                // Must be all digits
                if !num_str.chars().all(|c| c.is_ascii_digit()) {
                    output.push_str("ERR\n");
                    continue;
                }
                
                // No leading zeros unless the number is just "0"
                if num_str.len() > 1 && num_str.starts_with('0') {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let n: u32 = match num_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                if n < 1 || n > 3999 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                output.push_str(&to_roman(n));
                output.push('\n');
            }
            "fromroman" => {
                if parts.len() != 2 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let roman = parts[1];
                
                match from_roman(roman) {
                    Some(value) => {
                        output.push_str(&value.to_string());
                        output.push('\n');
                    }
                    None => {
                        output.push_str("ERR\n");
                    }
                }
            }
            "add" => {
                if parts.len() != 3 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                let roman1 = parts[1];
                let roman2 = parts[2];
                
                let val1 = match from_roman(roman1) {
                    Some(v) => v,
                    None => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                let val2 = match from_roman(roman2) {
                    Some(v) => v,
                    None => {
                        output.push_str("ERR\n");
                        continue;
                    }
                };
                
                let sum = val1 + val2;
                
                if sum < 1 || sum > 3999 {
                    output.push_str("ERR\n");
                    continue;
                }
                
                output.push_str(&to_roman(sum));
                output.push('\n');
            }
            _ => {
                output.push_str("ERR\n");
            }
        }
    }
    
    print!("{}", output);
}

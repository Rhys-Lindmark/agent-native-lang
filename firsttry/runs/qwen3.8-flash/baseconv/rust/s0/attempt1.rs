use std::io::{self, Read};

fn char_to_digit(c: char) -> Option<u32> {
    if c.is_ascii_digit() {
        Some((c as u8 - b'0') as u32)
    } else if c.is_ascii_alphabetic() {
        let lower = c.to_ascii_lowercase();
        if lower >= 'a' && lower <= 'z' {
            Some(10 + (lower as u8 - b'a') as u32)
        } else {
            None
        }
    } else {
        None
    }
}

fn digit_to_char(d: u32) -> char {
    if d < 10 {
        (b'0' + d as u8) as char
    } else {
        (b'a' + (d - 10) as u8) as char
    }
}

fn is_valid_base_str(s: &str) -> bool {
    // Must be decimal integer from 2 to 36 without sign or leading zeros
    if s.is_empty() {
        return false;
    }
    // Check all chars are digits
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return false;
        }
    }
    // No leading zeros unless the number itself is "0", but bases start at 2 so no issue
    // Actually, "0" would not be valid base anyway since min is 2. But check leading zero rule:
    // "without sign or leading zeros". So "02" is invalid. "0" is invalid because base must be 2-36.
    if s.len() > 1 && s.starts_with('0') {
        return false;
    }
    let val: u32 = match s.parse() {
        Ok(v) => v,
        Err(_) => return false,
    };
    val >= 2 && val <= 36
}

fn parse_base(s: &str) -> Option<u32> {
    if !is_valid_base_str(s) {
        return None;
    }
    s.parse().ok()
}

fn convert_line(line: &str) -> String {
    // Split by single spaces
    let parts: Vec<&str> = line.split(' ').collect();
    if parts.len() != 3 {
        return "ERR".to_string();
    }

    let f_str = parts[0];
    let t_str = parts[1];
    let d_str = parts[2];

    // Parse F and T first
    let f = match parse_base(f_str) {
        Some(b) => b,
        None => return "ERR".to_string(),
    };
    let t = match parse_base(t_str) {
        Some(b) => b,
        None => return "ERR".to_string(),
    };

    // D must be one or more digits valid in base F
    if d_str.is_empty() {
        return "ERR".to_string();
    }

    let mut value: u64 = 0;
    let overflow_limit: u64 = 1u64 << 64; // This won't fit in u64, so we need careful handling

    // We'll accumulate and check for overflow against 2^64
    // 2^64 = 18446744073709551616
    // Max u64 is 2^64 - 1 = 18446744073709551615

    for c in d_str.chars() {
        let digit = match char_to_digit(c) {
            Some(d) => d,
            None => return "ERR".to_string(),
        };
        if digit >= f {
            return "ERR".to_string();
        }

        // Check if value * f + digit >= 2^64
        // If value > (2^64 - 1 - digit) / f, then overflow
        // Or more simply: if value > (u64::MAX - digit) / f, then overflow
        
        let max_before_mul = (u64::MAX - digit as u64) / f as u64;
        if value > max_before_mul {
            return "OVERFLOW".to_string();
        }
        
        value = value * f as u64 + digit as u64;
    }

    // Now convert value to base t
    if value == 0 {
        return "0".to_string();
    }

    let mut result = Vec::new();
    let mut v = value;
    while v > 0 {
        let rem = (v % t as u64) as u32;
        result.push(digit_to_char(rem));
        v /= t as u64;
    }
    result.reverse();
    result.into_iter().collect()
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut output_lines = Vec::new();
    for line in input.lines() {
        // Handle empty lines? The problem says "Each non-empty input line". 
        // If a line is empty, it doesn't have exactly three tokens, so ERR.
        let trimmed = line.trim_end_matches('\r'); // handle Windows line endings just in case, though split on space should be fine
        // Actually, the problem says tokens separated by single spaces. Let's use the raw line.
        // If the line is empty after trimming newline, it has 0 tokens -> ERR
        let result = convert_line(trimmed);
        output_lines.push(result);
    }

    print!("{}", output_lines.join("\n"));
    if !output_lines.is_empty() {
        println!();
    }
}

use std::io::{self, BufRead, Write};

fn encode(s: &str) -> String {
    if s.is_empty() {
        return String::new();
    }
    
    let mut result = String::new();
    let chars: Vec<char> = s.chars().collect();
    let mut i = 0;
    
    while i < chars.len() {
        let current_char = chars[i];
        let mut count = 1;
        
        while i + count < chars.len() && chars[i + count] == current_char {
            count += 1;
        }
        
        result.push_str(&count.to_string());
        result.push(current_char);
        
        i += count;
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
        // Parse the count
        if !chars[i].is_ascii_digit() {
            return Err(());
        }
        
        let count_start = i;
        
        // First digit cannot be '0' unless it's the only digit
        if chars[i] == '0' {
            // If it's '0', it must be followed by a letter (invalid since count must be >= 1)
            // Actually, "0" alone is invalid, and "0a" is invalid, "01a" is invalid
            // So if we see '0', it's invalid
            return Err(());
        }
        
        while i < chars.len() && chars[i].is_ascii_digit() {
            i += 1;
        }
        
        if i >= chars.len() {
            return Err(());
        }
        
        // Parse the count as a number
        let count_str: String = chars[count_start..i].iter().collect();
        let count: usize = match count_str.parse() {
            Ok(n) => n,
            Err(_) => return Err(()),
        };
        
        if count == 0 {
            return Err(());
        }
        
        // Parse the letter
        if !chars[i].is_ascii_alphabetic() {
            return Err(());
        }
        
        let letter = chars[i];
        i += 1;
        
        // Append the letter count times
        for _ in 0..count {
            result.push(letter);
        }
    }
    
    Ok(result)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };
        
        // Skip completely empty lines
        if line.is_empty() {
            continue;
        }
        
        // Parse command and rest
        if line.len() < 2 || line.as_bytes()[1] != b' ' {
            // Invalid format, but we should still handle it
            // According to spec, each line is "E <s>" or "D <s>"
            // If it doesn't match, we could skip or treat as error
            // Let's be lenient and skip malformed lines
            continue;
        }
        
        let command = line.as_bytes()[0];
        let rest = &line[2..];
        
        match command {
            b'E' => {
                let encoded = encode(rest);
                writeln!(out, "{}", encoded).unwrap();
            }
            b'D' => {
                match decode(rest) {
                    Ok(decoded) => writeln!(out, "{}", decoded).unwrap(),
                    Err(_) => writeln!(out, "ERR").unwrap(),
                }
            }
            _ => {
                // Unknown command, skip
                continue;
            }
        }
    }
}

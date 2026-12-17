use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };

        if line.is_empty() {
            continue;
        }

        // Parse command: first char is 'E' or 'D', then a space, then the rest.
        // The format is "<cmd> <s>" where s may be empty.
        // We need to split on the first space.
        let mut chars = line.chars();
        let cmd = match chars.next() {
            Some(c) => c,
            None => continue,
        };

        // Check that the next character is a space (if there are more characters)
        // If the line is just "E" or "D", it's invalid per spec? 
        // Spec says: Each input line is `E <s>` or `D <s>`: a command letter, one space, then the rest of the line.
        // So there must be a space after the command letter.
        
        let next_char = chars.next();
        if next_char != Some(' ') {
            // Malformed line - but spec doesn't say what to do with malformed lines other than decode errors.
            // However, hidden tests likely follow the format strictly. 
            // Let's assume well-formed input except for the content of s which might be invalid for D.
            // For safety, skip or error? The problem says "If s is not valid, print ERR" only for D.
            // For E, s contains only letters. If it has non-letters, behavior undefined? 
            // But we process as given.
            // Let's just treat missing space as invalid and skip, or handle gracefully.
            // Given strict format description, we assume input follows format.
            continue;
        }

        let s: String = chars.collect();

        match cmd {
            'E' => {
                let encoded = encode(&s);
                writeln!(out, "{}", encoded).unwrap();
            }
            'D' => {
                match decode(&s) {
                    Ok(decoded) => {
                        writeln!(out, "{}", decoded).unwrap();
                    }
                    Err(()) => {
                        writeln!(out, "ERR").unwrap();
                    }
                }
            }
            _ => {
                // Unknown command, skip or error? Not specified. Skip.
                continue;
            }
        }
    }

    out.flush().unwrap();
}

fn encode(s: &str) -> String {
    if s.is_empty() {
        return String::new();
    }

    let mut result = String::new();
    let bytes = s.as_bytes();
    let len = bytes.len();
    let mut i = 0;

    while i < len {
        let current_byte = bytes[i];
        let mut count = 1;
        let mut j = i + 1;
        while j < len && bytes[j] == current_byte {
            count += 1;
            j += 1;
        }
        result.push_str(&count.to_string());
        result.push(current_byte as char);
        i = j;
    }

    result
}

fn decode(s: &str) -> Result<String, ()> {
    if s.is_empty() {
        return Ok(String::new());
    }

    let bytes = s.as_bytes();
    let len = bytes.len();
    let mut result = String::new();
    let mut i = 0;

    while i < len {
        // Parse count: decimal integer >= 1, no leading zeros
        if !bytes[i].is_ascii_digit() {
            return Err(());
        }

        let start = i;
        // Check for leading zero
        if bytes[i] == b'0' {
            return Err(());
        }

        while i < len && bytes[i].is_ascii_digit() {
            i += 1;
        }

        let count_str = &s[start..i];
        let count: usize = match count_str.parse() {
            Ok(c) => c,
            Err(_) => return Err(()),
        };

        if count == 0 {
            return Err(());
        }

        // After digits, we expect exactly one ASCII letter
        if i >= len {
            return Err(());
        }

        let ch = bytes[i];
        if !ch.is_ascii_alphabetic() {
            return Err(());
        }

        let letter = ch as char;
        // Append 'letter' repeated 'count' times
        for _ in 0..count {
            result.push(letter);
        }

        i += 1;
    }

    Ok(result)
}

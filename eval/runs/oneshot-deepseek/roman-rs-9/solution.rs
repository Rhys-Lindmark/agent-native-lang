use std::io::{self, Read, Write};

const VALS: [i32; 13] = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1];
const SYMS: [&str; 13] = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"];

fn to_roman(mut n: i32) -> String {
    let mut s = String::new();
    for i in 0..13 {
        while n >= VALS[i] {
            s.push_str(SYMS[i]);
            n -= VALS[i];
        }
    }
    s
}

fn from_roman(s: &str) -> Option<i32> {
    // Validate: must be non-empty, uppercase only, and canonical
    if s.is_empty() {
        return None;
    }
    for c in s.chars() {
        if !matches!(c, 'I' | 'V' | 'X' | 'L' | 'C' | 'D' | 'M') {
            return None;
        }
    }
    // Parse greedily
    let bytes = s.as_bytes();
    let mut val = 0i32;
    let mut i = 0;
    while i < bytes.len() {
        let mut matched = false;
        for k in 0..13 {
            let sym = SYMS[k].as_bytes();
            if i + sym.len() <= bytes.len() && &bytes[i..i + sym.len()] == sym {
                val += VALS[k];
                i += sym.len();
                matched = true;
                break;
            }
        }
        if !matched {
            return None;
        }
    }
    if val < 1 || val > 3999 {
        return None;
    }
    // Canonical check
    if to_roman(val) != s {
        return None;
    }
    Some(val)
}

fn parse_positive(s: &str) -> Option<i32> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None;
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    s.parse::<i32>().ok()
}

fn process_line(line: &str) -> String {
    let tokens: Vec<&str> = line.split(' ').collect();
    if tokens.is_empty() || tokens.iter().any(|t| t.is_empty()) {
        return "ERR".to_string();
    }
    match tokens[0] {
        "toroman" => {
            if tokens.len() != 2 {
                return "ERR".to_string();
            }
            match parse_positive(tokens[1]) {
                Some(n) if (1..=3999).contains(&n) => to_roman(n),
                _ => "ERR".to_string(),
            }
        }
        "fromroman" => {
            if tokens.len() != 2 {
                return "ERR".to_string();
            }
            match from_roman(tokens[1]) {
                Some(n) => n.to_string(),
                None => "ERR".to_string(),
            }
        }
        "add" => {
            if tokens.len() != 3 {
                return "ERR".to_string();
            }
            match (from_roman(tokens[1]), from_roman(tokens[2])) {
                (Some(a), Some(b)) => {
                    let sum = a + b;
                    if sum < 1 || sum > 3999 {
                        "ERR".to_string()
                    } else {
                        to_roman(sum)
                    }
                }
                _ => "ERR".to_string(),
            }
        }
        _ => "ERR".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let result = process_line(trimmed);
        writeln!(out, "{}", result).unwrap();
    }
}

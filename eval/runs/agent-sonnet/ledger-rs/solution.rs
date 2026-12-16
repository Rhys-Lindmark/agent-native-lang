use std::collections::HashMap;
use std::io::{self, Read, Write};

fn parse_amt(s: &str) -> Option<i128> {
    if let Ok(v) = s.parse::<i128>() {
        return Some(v);
    }
    let t = s.strip_prefix('-').or_else(|| s.strip_prefix('+')).unwrap_or(s);
    if !t.is_empty() && t.bytes().all(|b| b.is_ascii_digit()) {
        return Some(if s.starts_with('-') { i128::MIN / 4 } else { i128::MAX / 4 });
    }
    None
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut acc: HashMap<String, i128> = HashMap::new();
    let mut out = String::new();
    for line in input.lines() {
        let t: Vec<&str> = line.split_whitespace().collect();
        if t.is_empty() {
            continue;
        }
        let res: String = match t[0] {
            "OPEN" if t.len() >= 2 => {
                if acc.contains_key(t[1]) {
                    "ERR exists".into()
                } else {
                    acc.insert(t[1].to_string(), 0);
                    "OK".into()
                }
            }
            "BALANCE" if t.len() >= 2 => match acc.get(t[1]) {
                Some(b) => b.to_string(),
                None => "ERR unknown".into(),
            },
            "DEPOSIT" | "WITHDRAW" if t.len() >= 3 => {
                if !acc.contains_key(t[1]) {
                    "ERR unknown".into()
                } else {
                    match parse_amt(t[2]) {
                        Some(a) if a > 0 => {
                            let b = acc.get_mut(t[1]).unwrap();
                            if t[0] == "DEPOSIT" {
                                *b += a;
                                "OK".into()
                            } else if a > *b {
                                "ERR insufficient".into()
                            } else {
                                *b -= a;
                                "OK".into()
                            }
                        }
                        _ => "ERR amount".into(),
                    }
                }
            }
            "TRANSFER" if t.len() >= 4 => {
                if !acc.contains_key(t[1]) || !acc.contains_key(t[2]) {
                    "ERR unknown".into()
                } else if t[1] == t[2] {
                    "ERR self".into()
                } else {
                    match parse_amt(t[3]) {
                        Some(a) if a > 0 => {
                            if a > acc[t[1]] {
                                "ERR insufficient".into()
                            } else {
                                *acc.get_mut(t[1]).unwrap() -= a;
                                *acc.get_mut(t[2]).unwrap() += a;
                                "OK".into()
                            }
                        }
                        _ => "ERR amount".into(),
                    }
                }
            }
            _ => "ERR amount".into(),
        };
        out.push_str(&res);
        out.push('\n');
    }
    let total: i128 = acc.values().sum();
    out.push_str(&format!("TOTAL {}\n", total));
    io::stdout().write_all(out.as_bytes()).unwrap();
}

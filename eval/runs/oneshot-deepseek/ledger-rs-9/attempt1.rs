use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut accounts: HashMap<String, i64> = HashMap::new();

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
        let cmd = parts[0];

        match cmd {
            "OPEN" => {
                if parts.len() < 2 {
                    // Malformed; treat as unknown command silently? We'll just skip.
                    continue;
                }
                let name = parts[1];
                if accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR exists");
                } else {
                    accounts.insert(name.to_string(), 0);
                    let _ = writeln!(out, "OK");
                }
            }
            "DEPOSIT" => {
                if parts.len() < 3 {
                    continue;
                }
                let name = parts[1];
                let amt_str = parts[2];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let amt = match parse_positive(amt_str) {
                    Some(a) => a,
                    None => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                *accounts.get_mut(name).unwrap() += amt;
                let _ = writeln!(out, "OK");
            }
            "WITHDRAW" => {
                if parts.len() < 3 {
                    continue;
                }
                let name = parts[1];
                let amt_str = parts[2];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let amt = match parse_positive(amt_str) {
                    Some(a) => a,
                    None => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                let bal = *accounts.get(name).unwrap();
                if amt > bal {
                    let _ = writeln!(out, "ERR insufficient");
                    continue;
                }
                *accounts.get_mut(name).unwrap() -= amt;
                let _ = writeln!(out, "OK");
            }
            "TRANSFER" => {
                if parts.len() < 4 {
                    continue;
                }
                let from = parts[1];
                let to = parts[2];
                let amt_str = parts[3];
                let from_exists = accounts.contains_key(from);
                let to_exists = accounts.contains_key(to);
                if !from_exists || !to_exists {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                if from == to {
                    let _ = writeln!(out, "ERR self");
                    continue;
                }
                let amt = match parse_positive(amt_str) {
                    Some(a) => a,
                    None => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                let from_bal = *accounts.get(from).unwrap();
                if amt > from_bal {
                    let _ = writeln!(out, "ERR insufficient");
                    continue;
                }
                *accounts.get_mut(from).unwrap() -= amt;
                *accounts.get_mut(to).unwrap() += amt;
                let _ = writeln!(out, "OK");
            }
            "BALANCE" => {
                if parts.len() < 2 {
                    continue;
                }
                let name = parts[1];
                match accounts.get(name) {
                    Some(&bal) => {
                        let _ = writeln!(out, "{}", bal);
                    }
                    None => {
                        let _ = writeln!(out, "ERR unknown");
                    }
                }
            }
            _ => {
                // Unknown command; skip.
            }
        }
    }

    let total: i64 = accounts.values().sum();
    let _ = writeln!(out, "TOTAL {}", total);
    let _ = out.flush();
}

fn parse_positive(s: &str) -> Option<i64> {
    match s.parse::<i64>() {
        Ok(v) if v > 0 => Some(v),
        _ => None,
    }
}

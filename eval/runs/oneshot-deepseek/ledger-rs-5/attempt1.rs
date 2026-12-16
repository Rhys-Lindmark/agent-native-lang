use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn parse_amount(s: &str) -> Option<i64> {
    // Must be a valid integer token; parse as i64. Reject if parse fails.
    s.parse::<i64>().ok()
}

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
        let tokens: Vec<&str> = trimmed.split_whitespace().collect();
        if tokens.is_empty() {
            continue;
        }
        let cmd = tokens[0];

        match cmd {
            "OPEN" => {
                if tokens.len() < 2 {
                    // Malformed; treat as unknown-ish. Task doesn't specify; skip quietly.
                    // But we must print one line per command. Use ERR unknown as fallback.
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = tokens[1];
                if accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR exists");
                } else {
                    accounts.insert(name.to_string(), 0);
                    let _ = writeln!(out, "OK");
                }
            }
            "DEPOSIT" => {
                if tokens.len() < 3 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = tokens[1];
                let amt_tok = tokens[2];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                match parse_amount(amt_tok) {
                    Some(a) if a > 0 => {
                        *accounts.get_mut(name).unwrap() += a;
                        let _ = writeln!(out, "OK");
                    }
                    _ => {
                        let _ = writeln!(out, "ERR amount");
                    }
                }
            }
            "WITHDRAW" => {
                if tokens.len() < 3 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = tokens[1];
                let amt_tok = tokens[2];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                match parse_amount(amt_tok) {
                    Some(a) if a > 0 => {
                        let bal = *accounts.get(name).unwrap();
                        if a > bal {
                            let _ = writeln!(out, "ERR insufficient");
                        } else {
                            *accounts.get_mut(name).unwrap() -= a;
                            let _ = writeln!(out, "OK");
                        }
                    }
                    _ => {
                        let _ = writeln!(out, "ERR amount");
                    }
                }
            }
            "TRANSFER" => {
                if tokens.len() < 4 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let from = tokens[1];
                let to = tokens[2];
                let amt_tok = tokens[3];
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                if from == to {
                    let _ = writeln!(out, "ERR self");
                    continue;
                }
                match parse_amount(amt_tok) {
                    Some(a) if a > 0 => {
                        let bal = *accounts.get(from).unwrap();
                        if a > bal {
                            let _ = writeln!(out, "ERR insufficient");
                        } else {
                            *accounts.get_mut(from).unwrap() -= a;
                            *accounts.get_mut(to).unwrap() += a;
                            let _ = writeln!(out, "OK");
                        }
                    }
                    _ => {
                        let _ = writeln!(out, "ERR amount");
                    }
                }
            }
            "BALANCE" => {
                if tokens.len() < 2 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = tokens[1];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                } else {
                    let bal = *accounts.get(name).unwrap();
                    let _ = writeln!(out, "{}", bal);
                }
            }
            _ => {
                let _ = writeln!(out, "ERR unknown");
            }
        }
    }

    let total: i64 = accounts.values().sum();
    let _ = writeln!(out, "TOTAL {}", total);
}

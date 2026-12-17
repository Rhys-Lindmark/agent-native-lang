use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn parse_amount(s: &str) -> Option<i64> {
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
        let cmd = tokens[0];

        match cmd {
            "OPEN" => {
                if tokens.len() < 2 {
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
                    continue;
                }
                let name = tokens[1];
                let amt = match parse_amount(tokens[2]) {
                    Some(v) => v,
                    None => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                } else if amt <= 0 {
                    let _ = writeln!(out, "ERR amount");
                } else {
                    if let Some(bal) = accounts.get_mut(name) {
                        *bal += amt;
                    }
                    let _ = writeln!(out, "OK");
                }
            }
            "WITHDRAW" => {
                if tokens.len() < 3 {
                    continue;
                }
                let name = tokens[1];
                let amt = match parse_amount(tokens[2]) {
                    Some(v) => v,
                    None => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                } else if amt <= 0 {
                    let _ = writeln!(out, "ERR amount");
                } else {
                    let bal = *accounts.get(name).unwrap();
                    if amt > bal {
                        let _ = writeln!(out, "ERR insufficient");
                    } else {
                        if let Some(b) = accounts.get_mut(name) {
                            *b -= amt;
                        }
                        let _ = writeln!(out, "OK");
                    }
                }
            }
            "TRANSFER" => {
                if tokens.len() < 4 {
                    continue;
                }
                let from = tokens[1];
                let to = tokens[2];
                let amt = match parse_amount(tokens[3]) {
                    Some(v) => v,
                    None => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                let from_exists = accounts.contains_key(from);
                let to_exists = accounts.contains_key(to);
                if !from_exists || !to_exists {
                    let _ = writeln!(out, "ERR unknown");
                } else if from == to {
                    let _ = writeln!(out, "ERR self");
                } else if amt <= 0 {
                    let _ = writeln!(out, "ERR amount");
                } else {
                    let from_bal = *accounts.get(from).unwrap();
                    if amt > from_bal {
                        let _ = writeln!(out, "ERR insufficient");
                    } else {
                        if let Some(b) = accounts.get_mut(from) {
                            *b -= amt;
                        }
                        if let Some(b) = accounts.get_mut(to) {
                            *b += amt;
                        }
                        let _ = writeln!(out, "OK");
                    }
                }
            }
            "BALANCE" => {
                if tokens.len() < 2 {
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
                // Unknown command; ignore (not specified in task)
            }
        }
    }

    let total: i64 = accounts.values().sum();
    let _ = writeln!(out, "TOTAL {}", total);
    let _ = out.flush();
}

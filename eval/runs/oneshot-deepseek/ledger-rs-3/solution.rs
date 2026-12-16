use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());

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
                let name = tokens[1];
                if accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR exists");
                } else {
                    accounts.insert(name.to_string(), 0);
                    let _ = writeln!(out, "OK");
                }
            }
            "DEPOSIT" => {
                let name = tokens[1];
                let amt_str = tokens[2];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let amt = match amt_str.parse::<i64>() {
                    Ok(v) if v > 0 => v,
                    _ => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                *accounts.get_mut(name).unwrap() += amt;
                let _ = writeln!(out, "OK");
            }
            "WITHDRAW" => {
                let name = tokens[1];
                let amt_str = tokens[2];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let amt = match amt_str.parse::<i64>() {
                    Ok(v) if v > 0 => v,
                    _ => {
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
                let from = tokens[1];
                let to = tokens[2];
                let amt_str = tokens[3];
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                if from == to {
                    let _ = writeln!(out, "ERR self");
                    continue;
                }
                let amt = match amt_str.parse::<i64>() {
                    Ok(v) if v > 0 => v,
                    _ => {
                        let _ = writeln!(out, "ERR amount");
                        continue;
                    }
                };
                let bal = *accounts.get(from).unwrap();
                if amt > bal {
                    let _ = writeln!(out, "ERR insufficient");
                    continue;
                }
                *accounts.get_mut(from).unwrap() -= amt;
                *accounts.get_mut(to).unwrap() += amt;
                let _ = writeln!(out, "OK");
            }
            "BALANCE" => {
                let name = tokens[1];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let bal = *accounts.get(name).unwrap();
                let _ = writeln!(out, "{}", bal);
            }
            _ => {
                // Unknown command; nothing specified, ignore.
            }
        }
    }

    let total: i64 = accounts.values().sum();
    let _ = writeln!(out, "TOTAL {}", total);
}

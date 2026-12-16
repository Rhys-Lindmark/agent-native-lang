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
        let tokens: Vec<&str> = trimmed.split_whitespace().collect();
        let cmd = tokens[0];

        match cmd {
            "OPEN" => {
                let name = tokens[1];
                if accounts.contains_key(name) {
                    writeln!(out, "ERR exists").unwrap();
                } else {
                    accounts.insert(name.to_string(), 0);
                    writeln!(out, "OK").unwrap();
                }
            }
            "DEPOSIT" => {
                let name = tokens[1];
                let amt: i64 = match tokens[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        // Can't parse as integer — treat as invalid amount, but
                        // need to check order: unknown before amount.
                        if !accounts.contains_key(name) {
                            writeln!(out, "ERR unknown").unwrap();
                        } else {
                            writeln!(out, "ERR amount").unwrap();
                        }
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                } else if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                } else {
                    *accounts.get_mut(name).unwrap() += amt;
                    writeln!(out, "OK").unwrap();
                }
            }
            "WITHDRAW" => {
                let name = tokens[1];
                let amt: i64 = match tokens[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        if !accounts.contains_key(name) {
                            writeln!(out, "ERR unknown").unwrap();
                        } else {
                            writeln!(out, "ERR amount").unwrap();
                        }
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                } else if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                } else if *accounts.get(name).unwrap() < amt {
                    writeln!(out, "ERR insufficient").unwrap();
                } else {
                    *accounts.get_mut(name).unwrap() -= amt;
                    writeln!(out, "OK").unwrap();
                }
            }
            "TRANSFER" => {
                let from = tokens[1];
                let to = tokens[2];
                let amt: i64 = match tokens[3].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        if !accounts.contains_key(from) || !accounts.contains_key(to) {
                            writeln!(out, "ERR unknown").unwrap();
                        } else if from == to {
                            writeln!(out, "ERR self").unwrap();
                        } else {
                            writeln!(out, "ERR amount").unwrap();
                        }
                        continue;
                    }
                };
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    writeln!(out, "ERR unknown").unwrap();
                } else if from == to {
                    writeln!(out, "ERR self").unwrap();
                } else if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                } else if *accounts.get(from).unwrap() < amt {
                    writeln!(out, "ERR insufficient").unwrap();
                } else {
                    *accounts.get_mut(from).unwrap() -= amt;
                    *accounts.get_mut(to).unwrap() += amt;
                    writeln!(out, "OK").unwrap();
                }
            }
            "BALANCE" => {
                let name = tokens[1];
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                } else {
                    writeln!(out, "{}", accounts.get(name).unwrap()).unwrap();
                }
            }
            _ => {
                // Unknown command; not specified in task. Ignore silently.
            }
        }
    }

    let total: i64 = accounts.values().sum();
    writeln!(out, "TOTAL {}", total).unwrap();
}

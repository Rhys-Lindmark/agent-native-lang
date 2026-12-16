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
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let parts: Vec<&str> = line.split_whitespace().collect();
        let cmd = parts[0];

        match cmd {
            "OPEN" => {
                if parts.len() < 2 {
                    continue;
                }
                let name = parts[1];
                if accounts.contains_key(name) {
                    writeln!(out, "ERR exists").unwrap();
                } else {
                    accounts.insert(name.to_string(), 0);
                    writeln!(out, "OK").unwrap();
                }
            }
            "DEPOSIT" => {
                if parts.len() < 3 {
                    continue;
                }
                let name = parts[1];
                let amt: i64 = match parts[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        // Not a valid integer token; treat as amount error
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
                if parts.len() < 3 {
                    continue;
                }
                let name = parts[1];
                let amt: i64 = match parts[2].parse() {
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
                if parts.len() < 4 {
                    continue;
                }
                let from = parts[1];
                let to = parts[2];
                let amt: i64 = match parts[3].parse() {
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
                if parts.len() < 2 {
                    continue;
                }
                let name = parts[1];
                match accounts.get(name) {
                    Some(&b) => writeln!(out, "{}", b).unwrap(),
                    None => writeln!(out, "ERR unknown").unwrap(),
                }
            }
            _ => {
                // Unknown command; ignore
            }
        }
    }

    let total: i64 = accounts.values().sum();
    writeln!(out, "TOTAL {}", total).unwrap();
}

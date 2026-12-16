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
        if tokens.is_empty() {
            continue;
        }
        let cmd = tokens[0];

        match cmd {
            "OPEN" => {
                if tokens.len() < 2 {
                    continue;
                }
                let name = tokens[1];
                if accounts.contains_key(name) {
                    writeln!(out, "ERR exists").unwrap();
                } else {
                    accounts.insert(name.to_string(), 0);
                    writeln!(out, "OK").unwrap();
                }
            }
            "DEPOSIT" => {
                if tokens.len() < 3 {
                    continue;
                }
                let name = tokens[1];
                let amt: i64 = match tokens[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(out, "ERR amount").unwrap();
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                    continue;
                }
                *accounts.get_mut(name).unwrap() += amt;
                writeln!(out, "OK").unwrap();
            }
            "WITHDRAW" => {
                if tokens.len() < 3 {
                    continue;
                }
                let name = tokens[1];
                let amt: i64 = match tokens[2].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(out, "ERR amount").unwrap();
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                    continue;
                }
                let bal = *accounts.get(name).unwrap();
                if amt > bal {
                    writeln!(out, "ERR insufficient").unwrap();
                    continue;
                }
                *accounts.get_mut(name).unwrap() -= amt;
                writeln!(out, "OK").unwrap();
            }
            "TRANSFER" => {
                if tokens.len() < 4 {
                    continue;
                }
                let from = tokens[1];
                let to = tokens[2];
                let amt: i64 = match tokens[3].parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(out, "ERR amount").unwrap();
                        continue;
                    }
                };
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                if from == to {
                    writeln!(out, "ERR self").unwrap();
                    continue;
                }
                if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                    continue;
                }
                let bal = *accounts.get(from).unwrap();
                if amt > bal {
                    writeln!(out, "ERR insufficient").unwrap();
                    continue;
                }
                *accounts.get_mut(from).unwrap() -= amt;
                *accounts.get_mut(to).unwrap() += amt;
                writeln!(out, "OK").unwrap();
            }
            "BALANCE" => {
                if tokens.len() < 2 {
                    continue;
                }
                let name = tokens[1];
                match accounts.get(name) {
                    Some(bal) => writeln!(out, "{}", bal).unwrap(),
                    None => writeln!(out, "ERR unknown").unwrap(),
                }
            }
            _ => {
                // unknown command: ignore
            }
        }
    }

    let total: i64 = accounts.values().sum();
    writeln!(out, "TOTAL {}", total).unwrap();
}

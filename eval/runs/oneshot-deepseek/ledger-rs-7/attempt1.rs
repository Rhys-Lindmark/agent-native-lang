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
                    writeln!(out, "ERR unknown").unwrap();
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
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                let name = tokens[1];
                let amt_str = tokens[2];
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                let amt: i64 = match amt_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(out, "ERR amount").unwrap();
                        continue;
                    }
                };
                if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                    continue;
                }
                *accounts.get_mut(name).unwrap() += amt;
                writeln!(out, "OK").unwrap();
            }
            "WITHDRAW" => {
                if tokens.len() < 3 {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                let name = tokens[1];
                let amt_str = tokens[2];
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                let amt: i64 = match amt_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(out, "ERR amount").unwrap();
                        continue;
                    }
                };
                if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                    continue;
                }
                let bal = *accounts.get(name).unwrap();
                if bal < amt {
                    writeln!(out, "ERR insufficient").unwrap();
                    continue;
                }
                *accounts.get_mut(name).unwrap() -= amt;
                writeln!(out, "OK").unwrap();
            }
            "TRANSFER" => {
                if tokens.len() < 4 {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                let from = tokens[1];
                let to = tokens[2];
                let amt_str = tokens[3];
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                if from == to {
                    writeln!(out, "ERR self").unwrap();
                    continue;
                }
                let amt: i64 = match amt_str.parse() {
                    Ok(v) => v,
                    Err(_) => {
                        writeln!(out, "ERR amount").unwrap();
                        continue;
                    }
                };
                if amt <= 0 {
                    writeln!(out, "ERR amount").unwrap();
                    continue;
                }
                let from_bal = *accounts.get(from).unwrap();
                if from_bal < amt {
                    writeln!(out, "ERR insufficient").unwrap();
                    continue;
                }
                *accounts.get_mut(from).unwrap() -= amt;
                *accounts.get_mut(to).unwrap() += amt;
                writeln!(out, "OK").unwrap();
            }
            "BALANCE" => {
                if tokens.len() < 2 {
                    writeln!(out, "ERR unknown").unwrap();
                    continue;
                }
                let name = tokens[1];
                match accounts.get(name) {
                    Some(bal) => writeln!(out, "{}", bal).unwrap(),
                    None => writeln!(out, "ERR unknown").unwrap(),
                }
            }
            _ => {
                writeln!(out, "ERR unknown").unwrap();
            }
        }
    }

    let total: i64 = accounts.values().sum();
    writeln!(out, "TOTAL {}", total).unwrap();
}

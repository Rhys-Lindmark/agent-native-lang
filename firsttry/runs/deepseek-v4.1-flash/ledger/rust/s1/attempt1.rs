use std::collections::HashMap;
use std::io::{self, BufRead, BufWriter, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = BufWriter::new(stdout.lock());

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
        match tokens[0] {
            "OPEN" => {
                if tokens.len() < 2 {
                    writeln!(out, "ERR unknown").ok();
                    continue;
                }
                let name = tokens[1];
                if accounts.contains_key(name) {
                    writeln!(out, "ERR exists").ok();
                } else {
                    accounts.insert(name.to_string(), 0);
                    writeln!(out, "OK").ok();
                }
            }
            "DEPOSIT" => {
                if tokens.len() < 3 {
                    writeln!(out, "ERR unknown").ok();
                    continue;
                }
                let name = tokens[1];
                let amt = parse_amount(tokens[2]);
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").ok();
                } else if amt.is_none() || amt.unwrap() <= 0 {
                    writeln!(out, "ERR amount").ok();
                } else {
                    *accounts.get_mut(name).unwrap() += amt.unwrap();
                    writeln!(out, "OK").ok();
                }
            }
            "WITHDRAW" => {
                if tokens.len() < 3 {
                    writeln!(out, "ERR unknown").ok();
                    continue;
                }
                let name = tokens[1];
                let amt = parse_amount(tokens[2]);
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").ok();
                } else if amt.is_none() || amt.unwrap() <= 0 {
                    writeln!(out, "ERR amount").ok();
                } else {
                    let a = amt.unwrap();
                    let bal = *accounts.get(name).unwrap();
                    if a > bal {
                        writeln!(out, "ERR insufficient").ok();
                    } else {
                        *accounts.get_mut(name).unwrap() -= a;
                        writeln!(out, "OK").ok();
                    }
                }
            }
            "TRANSFER" => {
                if tokens.len() < 4 {
                    writeln!(out, "ERR unknown").ok();
                    continue;
                }
                let from = tokens[1];
                let to = tokens[2];
                let amt = parse_amount(tokens[3]);
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    writeln!(out, "ERR unknown").ok();
                } else if from == to {
                    writeln!(out, "ERR self").ok();
                } else if amt.is_none() || amt.unwrap() <= 0 {
                    writeln!(out, "ERR amount").ok();
                } else {
                    let a = amt.unwrap();
                    let bal = *accounts.get(from).unwrap();
                    if a > bal {
                        writeln!(out, "ERR insufficient").ok();
                    } else {
                        *accounts.get_mut(from).unwrap() -= a;
                        *accounts.get_mut(to).unwrap() += a;
                        writeln!(out, "OK").ok();
                    }
                }
            }
            "BALANCE" => {
                if tokens.len() < 2 {
                    writeln!(out, "ERR unknown").ok();
                    continue;
                }
                let name = tokens[1];
                if let Some(bal) = accounts.get(name) {
                    writeln!(out, "{}", bal).ok();
                } else {
                    writeln!(out, "ERR unknown").ok();
                }
            }
            _ => {
                writeln!(out, "ERR unknown").ok();
            }
        }
    }

    let total: i64 = accounts.values().sum();
    writeln!(out, "TOTAL {}", total).ok();
}

fn parse_amount(s: &str) -> Option<i64> {
    s.parse::<i64>().ok()
}

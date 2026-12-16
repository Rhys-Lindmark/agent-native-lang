use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut accounts: HashMap<String, i64> = HashMap::new();

    let parse_amount = |s: &str| -> Option<i64> {
        // Must be a positive integer. Reject anything that isn't a plain integer.
        // Use i64 to avoid overflow issues; check positivity.
        s.parse::<i64>().ok().filter(|&v| v > 0)
    };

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
                // OPEN name
                if parts.len() != 2 {
                    // Malformed; treat as unknown? Task doesn't specify. Print ERR unknown.
                    let _ = writeln!(out, "ERR unknown");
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
                // DEPOSIT name AMT
                if parts.len() != 3 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = parts[1];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                match parse_amount(parts[2]) {
                    None => {
                        let _ = writeln!(out, "ERR amount");
                    }
                    Some(amt) => {
                        let bal = accounts.get_mut(name).unwrap();
                        *bal += amt;
                        let _ = writeln!(out, "OK");
                    }
                }
            }
            "WITHDRAW" => {
                // WITHDRAW name AMT
                if parts.len() != 3 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = parts[1];
                if !accounts.contains_key(name) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                match parse_amount(parts[2]) {
                    None => {
                        let _ = writeln!(out, "ERR amount");
                    }
                    Some(amt) => {
                        let bal = accounts.get_mut(name).unwrap();
                        if *bal < amt {
                            let _ = writeln!(out, "ERR insufficient");
                        } else {
                            *bal -= amt;
                            let _ = writeln!(out, "OK");
                        }
                    }
                }
            }
            "TRANSFER" => {
                // TRANSFER from to AMT
                if parts.len() != 4 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let from = parts[1];
                let to = parts[2];
                // Check order: unknown, self, amount, insufficient
                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                if from == to {
                    let _ = writeln!(out, "ERR self");
                    continue;
                }
                match parse_amount(parts[3]) {
                    None => {
                        let _ = writeln!(out, "ERR amount");
                    }
                    Some(amt) => {
                        let from_bal = *accounts.get(from).unwrap();
                        if from_bal < amt {
                            let _ = writeln!(out, "ERR insufficient");
                        } else {
                            *accounts.get_mut(from).unwrap() -= amt;
                            *accounts.get_mut(to).unwrap() += amt;
                            let _ = writeln!(out, "OK");
                        }
                    }
                }
            }
            "BALANCE" => {
                // BALANCE name
                if parts.len() != 2 {
                    let _ = writeln!(out, "ERR unknown");
                    continue;
                }
                let name = parts[1];
                match accounts.get(name) {
                    Some(bal) => {
                        let _ = writeln!(out, "{}", bal);
                    }
                    None => {
                        let _ = writeln!(out, "ERR unknown");
                    }
                }
            }
            _ => {
                // Unknown command; task doesn't specify. Print ERR unknown.
                let _ = writeln!(out, "ERR unknown");
            }
        }
    }

    let total: i64 = accounts.values().sum();
    let _ = writeln!(out, "TOTAL {}", total);
    let _ = out.flush();
}

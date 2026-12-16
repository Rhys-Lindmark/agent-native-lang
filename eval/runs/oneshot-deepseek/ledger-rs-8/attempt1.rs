use std::collections::HashMap;
use std::io::{self, BufRead, Write};

fn parse_amount(s: &str) -> Option<i64> {
    // Must be a valid integer token; reject anything with non-digit (allow optional leading '-'? spec says integer token)
    // We'll parse as i64; if it's not a valid integer, treat as invalid (amount error).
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
                    // malformed; but spec doesn't define; treat as unknown? We'll just skip? Better: print ERR amount? Not defined.
                    // We'll assume well-formed input per spec. If malformed, print ERR amount as generic? Let's just continue.
                    writeln!(out, "ERR amount").ok();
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
                    writeln!(out, "ERR amount").ok();
                    continue;
                }
                let name = tokens[1];
                let amt = match parse_amount(tokens[2]) {
                    Some(a) => a,
                    None => {
                        // Not a valid integer -> amount error
                        // But check unknown first? Order: unknown before amount.
                        if !accounts.contains_key(name) {
                            writeln!(out, "ERR unknown").ok();
                        } else {
                            writeln!(out, "ERR amount").ok();
                        }
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").ok();
                } else if amt <= 0 {
                    writeln!(out, "ERR amount").ok();
                } else {
                    *accounts.get_mut(name).unwrap() += amt;
                    writeln!(out, "OK").ok();
                }
            }
            "WITHDRAW" => {
                if tokens.len() < 3 {
                    writeln!(out, "ERR amount").ok();
                    continue;
                }
                let name = tokens[1];
                let amt = match parse_amount(tokens[2]) {
                    Some(a) => a,
                    None => {
                        if !accounts.contains_key(name) {
                            writeln!(out, "ERR unknown").ok();
                        } else {
                            writeln!(out, "ERR amount").ok();
                        }
                        continue;
                    }
                };
                if !accounts.contains_key(name) {
                    writeln!(out, "ERR unknown").ok();
                } else if amt <= 0 {
                    writeln!(out, "ERR amount").ok();
                } else if *accounts.get(name).unwrap() < amt {
                    writeln!(out, "ERR insufficient").ok();
                } else {
                    *accounts.get_mut(name).unwrap() -= amt;
                    writeln!(out, "OK").ok();
                }
            }
            "TRANSFER" => {
                if tokens.len() < 4 {
                    writeln!(out, "ERR amount").ok();
                    continue;
                }
                let from = tokens[1];
                let to = tokens[2];
                let amt_parsed = parse_amount(tokens[3]);

                // Order: unknown (either), self, amount, insufficient
                let from_exists = accounts.contains_key(from);
                let to_exists = accounts.contains_key(to);

                if !from_exists || !to_exists {
                    writeln!(out, "ERR unknown").ok();
                } else if from == to {
                    writeln!(out, "ERR self").ok();
                } else {
                    let amt = match amt_parsed {
                        Some(a) => a,
                        None => {
                            writeln!(out, "ERR amount").ok();
                            continue;
                        }
                    };
                    if amt <= 0 {
                        writeln!(out, "ERR amount").ok();
                    } else if *accounts.get(from).unwrap() < amt {
                        writeln!(out, "ERR insufficient").ok();
                    } else {
                        *accounts.get_mut(from).unwrap() -= amt;
                        *accounts.get_mut(to).unwrap() += amt;
                        writeln!(out, "OK").ok();
                    }
                }
            }
            "BALANCE" => {
                if tokens.len() < 2 {
                    writeln!(out, "ERR amount").ok();
                    continue;
                }
                let name = tokens[1];
                match accounts.get(name) {
                    Some(bal) => {
                        writeln!(out, "{}", bal).ok();
                    }
                    None => {
                        writeln!(out, "ERR unknown").ok();
                    }
                }
            }
            _ => {
                // Unknown command; spec doesn't define. We'll ignore / print ERR amount? Safer to ignore silently? 
                // Let's not print anything to avoid breaking expected line counts? But spec says one result line per command.
                // For robustness, print ERR amount.
                writeln!(out, "ERR amount").ok();
            }
        }
    }

    let total: i64 = accounts.values().sum();
    writeln!(out, "TOTAL {}", total).ok();
}

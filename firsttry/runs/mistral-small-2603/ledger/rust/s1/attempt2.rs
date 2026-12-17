use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut accounts: HashMap<String, i64> = HashMap::new();
    let mut total: i64 = 0;

    for line in stdin.lock().lines() {
        let line = line.unwrap().trim().to_string();
        if line.is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        let command = parts[0];
        let result = match command {
            "OPEN" => {
                if parts.len() != 2 {
                    Some("ERR exists") // Invalid command format treated as exists error
                } else {
                    let name = parts[1].to_string();
                    if accounts.contains_key(&name) {
                        Some("ERR exists")
                    } else {
                        accounts.insert(name, 0);
                        Some("OK")
                    }
                }
            }
            "DEPOSIT" => {
                if parts.len() != 3 {
                    Some("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let name = parts[1].to_string();
                    let amount = match parts[2].parse::<i64>() {
                        Ok(n) if n > 0 => n,
                        _ => Some("ERR amount"),
                    };
                    match amount {
                        Some(err) => Some(err),
                        None => {
                            if !accounts.contains_key(&name) {
                                Some("ERR unknown")
                            } else {
                                *accounts.get_mut(&name).unwrap() += amount.unwrap();
                                total += amount.unwrap();
                                Some("OK")
                            }
                        }
                    }
                }
            }
            "WITHDRAW" => {
                if parts.len() != 3 {
                    Some("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let name = parts[1].to_string();
                    let amount = match parts[2].parse::<i64>() {
                        Ok(n) if n > 0 => n,
                        _ => Some("ERR amount"),
                    };
                    match amount {
                        Some(err) => Some(err),
                        None => {
                            if !accounts.contains_key(&name) {
                                Some("ERR unknown")
                            } else {
                                let balance = accounts.get(&name).unwrap();
                                if *balance < amount.unwrap() {
                                    Some("ERR insufficient")
                                } else {
                                    *accounts.get_mut(&name).unwrap() -= amount.unwrap();
                                    total -= amount.unwrap();
                                    Some("OK")
                                }
                            }
                        }
                    }
                }
            }
            "TRANSFER" => {
                if parts.len() != 4 {
                    Some("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let from = parts[1].to_string();
                    let to = parts[2].to_string();
                    let amount = match parts[3].parse::<i64>() {
                        Ok(n) if n > 0 => n,
                        _ => Some("ERR amount"),
                    };
                    match amount {
                        Some(err) => Some(err),
                        None => {
                            if from == to {
                                Some("ERR self")
                            } else if !accounts.contains_key(&from) || !accounts.contains_key(&to) {
                                Some("ERR unknown")
                            } else {
                                let from_balance = *accounts.get(&from).unwrap();
                                if from_balance < amount.unwrap() {
                                    Some("ERR insufficient")
                                } else {
                                    *accounts.get_mut(&from).unwrap() -= amount.unwrap();
                                    *accounts.get_mut(&to).unwrap() += amount.unwrap();
                                    Some("OK")
                                }
                            }
                        }
                    }
                }
            }
            "BALANCE" => {
                if parts.len() != 2 {
                    Some("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let name = parts[1].to_string();
                    if !accounts.contains_key(&name) {
                        Some("ERR unknown")
                    } else {
                        Some(accounts.get(&name).unwrap().to_string().as_str())
                    }
                }
            }
            _ => Some("ERR unknown"),
        };

        match result {
            Some(msg) => println!("{}", msg),
            None => (),
        }
    }

    println!("TOTAL {}", total);
}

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
                    Err("ERR exists") // Invalid command format treated as exists error
                } else {
                    let name = parts[1].to_string();
                    if accounts.contains_key(&name) {
                        Err("ERR exists")
                    } else {
                        accounts.insert(name, 0);
                        Ok(())
                    }
                }
            }
            "DEPOSIT" => {
                if parts.len() != 3 {
                    Err("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let name = parts[1].to_string();
                    let amount = match parts[2].parse::<i64>() {
                        Ok(n) if n > 0 => n,
                        _ => return Err("ERR amount"),
                    };
                    if !accounts.contains_key(&name) {
                        Err("ERR unknown")
                    } else {
                        *accounts.get_mut(&name).unwrap() += amount;
                        total += amount;
                        Ok(())
                    }
                }
            }
            "WITHDRAW" => {
                if parts.len() != 3 {
                    Err("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let name = parts[1].to_string();
                    let amount = match parts[2].parse::<i64>() {
                        Ok(n) if n > 0 => n,
                        _ => return Err("ERR amount"),
                    };
                    if !accounts.contains_key(&name) {
                        Err("ERR unknown")
                    } else {
                        let balance = accounts.get(&name).unwrap();
                        if *balance < amount {
                            Err("ERR insufficient")
                        } else {
                            *accounts.get_mut(&name).unwrap() -= amount;
                            total -= amount;
                            Ok(())
                        }
                    }
                }
            }
            "TRANSFER" => {
                if parts.len() != 4 {
                    Err("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let from = parts[1].to_string();
                    let to = parts[2].to_string();
                    let amount = match parts[3].parse::<i64>() {
                        Ok(n) if n > 0 => n,
                        _ => return Err("ERR amount"),
                    };
                    if from == to {
                        Err("ERR self")
                    } else if !accounts.contains_key(&from) || !accounts.contains_key(&to) {
                        Err("ERR unknown")
                    } else {
                        let from_balance = *accounts.get(&from).unwrap();
                        if from_balance < amount {
                            Err("ERR insufficient")
                        } else {
                            *accounts.get_mut(&from).unwrap() -= amount;
                            *accounts.get_mut(&to).unwrap() += amount;
                            Ok(())
                        }
                    }
                }
            }
            "BALANCE" => {
                if parts.len() != 2 {
                    Err("ERR unknown") // Invalid command format treated as unknown error
                } else {
                    let name = parts[1].to_string();
                    if !accounts.contains_key(&name) {
                        Err("ERR unknown")
                    } else {
                        Ok(())
                    }
                }
            }
            _ => Err("ERR unknown"),
        };

        match result {
            Ok(()) => {
                if command == "BALANCE" {
                    let name = parts[1].to_string();
                    println!("{}", accounts.get(&name).unwrap());
                } else {
                    println!("OK");
                }
            }
            Err(e) => println!("{}", e),
        }
    }

    println!("TOTAL {}", total);
}

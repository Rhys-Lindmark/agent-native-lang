use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut accounts: HashMap<String, i64> = HashMap::new();
    
    // Use lock() for better performance on stdin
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
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "OPEN" => {
                if parts.len() < 2 { continue; }
                let name = parts[1].to_string();
                if accounts.contains_key(&name) {
                    println!("ERR exists");
                } else {
                    accounts.insert(name, 0);
                    println!("OK");
                }
            }
            "DEPOSIT" => {
                if parts.len() < 3 { continue; }
                let name = parts[1];
                let amt_str = parts[2];
                
                if !accounts.contains_key(name) {
                    println!("ERR unknown");
                } else if let Ok(amt) = amt_str.parse::<i64>() {
                    if amt <= 0 {
                        println!("ERR amount");
                    } else {
                        if let Some(bal) = accounts.get_mut(name) {
                            *bal += amt;
                            println!("OK");
                        }
                    }
                } else {
                    println!("ERR amount");
                }
            }
            "WITHDRAW" => {
                if parts.len() < 3 { continue; }
                let name = parts[1];
                let amt_str = parts[2];

                if !accounts.contains_key(name) {
                    println!("ERR unknown");
                } else if let Ok(amt) = amt_str.parse::<i64>() {
                    if amt <= 0 {
                        println!("ERR amount");
                    } else {
                        let bal = *accounts.get(name).unwrap();
                        if bal < amt {
                            println!("ERR insufficient");
                        } else {
                            accounts.get_mut(name).unwrap(); // dummy to satisfy borrow checker if needed
                            let bal_mut = accounts.get_mut(name).unwrap();
                            *bal_mut -= amt;
                            println!("OK");
                        }
                    }
                } else {
                    println!("ERR amount");
                }
            }
            "TRANSFER" => {
                if parts.len() < 4 { continue; }
                let from = parts[1];
                let to = parts[2];
                let amt_str = parts[3];

                if !accounts.contains_key(from) || !accounts.contains_key(to) {
                    println!("ERR unknown");
                } else if from == to {
                    println!("ERR self");
                } else if let Ok(amt) = amt_str.parse::<i64>() {
                    if amt <= 0 {
                        println!("ERR amount");
                    } else {
                        let from_bal = *accounts.get(from).unwrap();
                        if from_bal < amt {
                            println!("ERR insufficient");
                        } else {
                            // Update balances
                            let from_bal_mut = accounts.get_mut(from).unwrap();
                            *from_bal_mut -= amt;
                            
                            // We need to re-fetch 'to' because the first get_mut borrows the map
                            // Since we already checked existence and from != to, we can safely unwrap
                            let to_bal_mut = accounts.get_mut(to).unwrap();
                            *to_bal_mut += amt;
                            println!("OK");
                        }
                    }
                } else {
                    println!("ERR amount");
                }
            }
            "BALANCE" => {
                if parts.len() < 2 { continue; }
                let name = parts[1];
                if let Some(bal) = accounts.get(name) {
                    println!("{}", bal);
                } else {
                    println!("ERR unknown");
                }
            }
            _ => {}
        }
    }

    let total: i64 = accounts.values().sum();
    println!("TOTAL {}", total);
}

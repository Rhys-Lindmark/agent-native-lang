use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut accounts: HashMap<String, i64> = HashMap::new();
    let mut total_balance: i64 = 0;

    for line in stdin.lock().lines() {
        let line = line.unwrap().trim().to_string();
        if line.is_empty() {
            continue;
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "OPEN" => {
                if parts.len() != 2 {
                    println!("ERR exists");
                    continue;
                }
                let name = parts[1].to_string();
                if accounts.contains_key(&name) {
                    println!("ERR exists");
                } else {
                    accounts.insert(name, 0);
                    println!("OK");
                }
            }
            "DEPOSIT" => {
                if parts.len() != 3 {
                    println!("ERR amount");
                    continue;
                }
                let name = parts[1].to_string();
                if let Ok(amount) = parts[2].parse::<i64>() {
                    if amount <= 0 {
                        println!("ERR amount");
                    } else if !accounts.contains_key(&name) {
                        println!("ERR unknown");
                    } else {
                        *accounts.get_mut(&name).unwrap() += amount;
                        total_balance += amount;
                        println!("OK");
                    }
                } else {
                    println!("ERR amount");
                }
            }
            "WITHDRAW" => {
                if parts.len() != 3 {
                    println!("ERR amount");
                    continue;
                }
                let name = parts[1].to_string();
                if let Ok(amount) = parts[2].parse::<i64>() {
                    if amount <= 0 {
                        println!("ERR amount");
                    } else if !accounts.contains_key(&name) {
                        println!("ERR unknown");
                    } else {
                        let balance = accounts.get(&name).unwrap();
                        if *balance < amount {
                            println!("ERR insufficient");
                        } else {
                            *accounts.get_mut(&name).unwrap() -= amount;
                            total_balance -= amount;
                            println!("OK");
                        }
                    }
                } else {
                    println!("ERR amount");
                }
            }
            "TRANSFER" => {
                if parts.len() != 4 {
                    println!("ERR amount");
                    continue;
                }
                let from = parts[1].to_string();
                let to = parts[2].to_string();
                if from == to {
                    println!("ERR self");
                    continue;
                }
                if let Ok(amount) = parts[3].parse::<i64>() {
                    if amount <= 0 {
                        println!("ERR amount");
                    } else if !accounts.contains_key(&from) || !accounts.contains_key(&to) {
                        println!("ERR unknown");
                    } else {
                        let from_balance = *accounts.get(&from).unwrap();
                        if from_balance < amount {
                            println!("ERR insufficient");
                        } else {
                            *accounts.get_mut(&from).unwrap() -= amount;
                            *accounts.get_mut(&to).unwrap() += amount;
                            total_balance -= amount;
                            total_balance += amount; // Net effect is 0, but we track both changes
                            println!("OK");
                        }
                    }
                } else {
                    println!("ERR amount");
                }
            }
            "BALANCE" => {
                if parts.len() != 2 {
                    println!("ERR unknown");
                    continue;
                }
                let name = parts[1].to_string();
                if !accounts.contains_key(&name) {
                    println!("ERR unknown");
                } else {
                    println!("{}", accounts.get(&name).unwrap());
                }
            }
            _ => println!("ERR unknown"),
        }
    }

    println!("TOTAL {}", total_balance);
}

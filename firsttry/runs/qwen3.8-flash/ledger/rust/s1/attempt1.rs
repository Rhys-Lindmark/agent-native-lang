use std::collections::HashMap;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut accounts: HashMap<String, i64> = HashMap::new();
    let mut total_output_lines: Vec<String> = Vec::new();

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let parts: Vec<&str> = trimmed.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        let cmd = parts[0];
        let mut result_line: Option<String> = None;

        match cmd {
            "OPEN" => {
                if parts.len() != 2 {
                    // Invalid format, but per spec names are non-empty tokens without spaces.
                    // If malformed, we might skip or error. The spec doesn't explicitly handle malformed commands beyond the listed errors.
                    // Assuming well-formed commands except for the specific error cases listed.
                    // Let's assume valid structure if not matching known errors.
                    // But to be safe, if args don't match expected count, maybe ignore? 
                    // The problem says "Read commands from stdin... Commands (names are non-empty tokens...)".
                    // It implies valid syntax. Let's assume correct arg counts for each command type.
                    continue;
                }
                let name = parts[1].to_string();
                if accounts.contains_key(&name) {
                    result_line = Some("ERR exists".to_string());
                } else {
                    accounts.insert(name, 0);
                    result_line = Some("OK".to_string());
                }
            }
            "DEPOSIT" => {
                if parts.len() != 3 {
                    continue;
                }
                let name = parts[1].to_string();
                let amt_str = parts[2];
                
                if !accounts.contains_key(&name) {
                    result_line = Some("ERR unknown".to_string());
                } else {
                    match parse_positive_int(amt_str) {
                        Some(amt) => {
                            *accounts.get_mut(&name).unwrap() += amt;
                            result_line = Some("OK".to_string());
                        }
                        None => {
                            result_line = Some("ERR amount".to_string());
                        }
                    }
                }
            }
            "WITHDRAW" => {
                if parts.len() != 3 {
                    continue;
                }
                let name = parts[1].to_string();
                let amt_str = parts[2];

                if !accounts.contains_key(&name) {
                    result_line = Some("ERR unknown".to_string());
                } else {
                    match parse_positive_int(amt_str) {
                        Some(amt) => {
                            let balance = accounts[&name];
                            if balance < amt {
                                result_line = Some("ERR insufficient".to_string());
                            } else {
                                *accounts.get_mut(&name).unwrap() -= amt;
                                result_line = Some("OK".to_string());
                            }
                        }
                        None => {
                            result_line = Some("ERR amount".to_string());
                        }
                    }
                }
            }
            "TRANSFER" => {
                if parts.len() != 4 {
                    continue;
                }
                let from_name = parts[1].to_string();
                let to_name = parts[2].to_string();
                let amt_str = parts[3];

                let from_exists = accounts.contains_key(&from_name);
                let to_exists = accounts.contains_key(&to_name);

                if !from_exists || !to_exists {
                    result_line = Some("ERR unknown".to_string());
                } else if from_name == to_name {
                    result_line = Some("ERR self".to_string());
                } else {
                    match parse_positive_int(amt_str) {
                        Some(amt) => {
                            let from_balance = accounts[&from_name];
                            if from_balance < amt {
                                result_line = Some("ERR insufficient".to_string());
                            } else {
                                *accounts.get_mut(&from_name).unwrap() -= amt;
                                *accounts.get_mut(&to_name).unwrap() += amt;
                                result_line = Some("OK".to_string());
                            }
                        }
                        None => {
                            result_line = Some("ERR amount".to_string());
                        }
                    }
                }
            }
            "BALANCE" => {
                if parts.len() != 2 {
                    continue;
                }
                let name = parts[1].to_string();
                if !accounts.contains_key(&name) {
                    result_line = Some("ERR unknown".to_string());
                } else {
                    result_line = Some(accounts[&name].to_string());
                }
            }
            _ => {
                // Unknown command, ignore? Spec doesn't say. Assume only listed commands.
                continue;
            }
        }

        if let Some(line) = result_line {
            println!("{}", line);
        }
    }

    let total: i64 = accounts.values().sum();
    println!("TOTAL {}", total);
}

fn parse_positive_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    
    // Check if it's a valid integer representation
    // Rust's i64::from_str_radix handles signs, so we need to check manually or post-parse.
    // We want strictly positive integers. No leading zeros issue specified, but standard parsing is fine.
    // Negative numbers and zero should fail.
    
    match s.parse::<i64>() {
        Ok(val) => {
            if val > 0 {
                Some(val)
            } else {
                None
            }
        }
        Err(_) => None,
    }
}

use std::collections::HashMap;
use std::io::{self, BufRead};

fn is_valid_qty(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    // Must be all digits
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return false;
        }
    }
    // No leading zero (unless it's just "0", but 0 is not positive)
    if s.starts_with('0') {
        return false;
    }
    true
}

fn parse_qty(s: &str) -> Option<u64> {
    if !is_valid_qty(s) {
        return None;
    }
    match s.parse::<u64>() {
        Ok(v) => Some(v),
        Err(_) => None,
    }
}

fn main() {
    let stdin = io::stdin();
    let mut stock: HashMap<String, u64> = HashMap::new();
    // order_id -> (sku, quantity)
    let mut orders: HashMap<String, (String, u64)> = HashMap::new();
    // Set of used order ids (to enforce one-time use)
    let mut used_orders: HashMap<String, ()> = HashMap::new();

    let stdout = io::stdout();
    let mut out = stdout.lock();

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let tokens: Vec<&str> = trimmed.split_whitespace().collect();
        if tokens.is_empty() {
            println!("ERR bad command");
            continue;
        }

        let cmd = tokens[0];
        let result = match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    "ERR bad command".to_string()
                } else {
                    let sku = tokens[1];
                    let qty_str = tokens[2];
                    match parse_qty(qty_str) {
                        None => "ERR qty".to_string(),
                        Some(qty) => {
                            *stock.entry(sku.to_string()).or_insert(0) += qty;
                            "OK".to_string()
                        }
                    }
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    "ERR bad command".to_string()
                } else {
                    let order_id = tokens[1];
                    let sku = tokens[2];
                    let qty_str = tokens[3];

                    // Check if order id already used
                    if used_orders.contains_key(order_id) {
                        "ERR order exists".to_string()
                    } else {
                        // Check qty validity
                        match parse_qty(qty_str) {
                            None => "ERR qty".to_string(),
                            Some(qty) => {
                                // Check if sku exists
                                if !stock.contains_key(sku) {
                                    "ERR unknown sku".to_string()
                                } else {
                                    // Calculate available: stock minus reserved
                                    let total_stock = *stock.get(sku).unwrap();
                                    let reserved_for_sku: u64 = orders.values()
                                        .filter(|(s, _)| s == sku)
                                        .map(|(_, q)| *q)
                                        .sum();
                                    let available = total_stock.saturating_sub(reserved_for_sku);
                                    if qty > available {
                                        "ERR insufficient".to_string()
                                    } else {
                                        // Reserve the order
                                        orders.insert(order_id.to_string(), (sku.to_string(), qty));
                                        used_orders.insert(order_id.to_string(), ());
                                        "OK".to_string()
                                    }
                                }
                            }
                        }
                    }
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let order_id = tokens[1];
                    if !used_orders.contains_key(order_id) {
                        "ERR unknown order".to_string()
                    } else if !orders.contains_key(order_id) {
                        // Order was used but not currently reserved (already shipped or cancelled)
                        "ERR not reserved".to_string()
                    } else {
                        // Ship: remove from orders AND decrease stock
                        let (sku, qty) = orders.remove(order_id).unwrap();
                        *stock.get_mut(&sku).unwrap() -= qty;
                        "OK".to_string()
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let order_id = tokens[1];
                    if !used_orders.contains_key(order_id) {
                        "ERR unknown order".to_string()
                    } else if !orders.contains_key(order_id) {
                        // Order was used but not currently reserved (already shipped or cancelled)
                        "ERR not reserved".to_string()
                    } else {
                        // Cancel: remove from orders, units become available again (stock unchanged, reservation removed)
                        let (_, _) = orders.remove(order_id).unwrap();
                        "OK".to_string()
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let sku = tokens[1];
                    if !stock.contains_key(sku) {
                        "ERR unknown sku".to_string()
                    } else {
                        let total_stock = *stock.get(sku).unwrap();
                        let reserved: u64 = orders.values()
                            .filter(|(s, _)| s == sku)
                            .map(|(_, q)| *q)
                            .sum();
                        let available = total_stock.saturating_sub(reserved);
                        format!("{} {}", available, reserved)
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };

        println!("{}", result);
    }
}

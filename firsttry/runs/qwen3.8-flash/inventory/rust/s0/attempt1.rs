use std::collections::{HashMap, HashSet};
use std::io::{self, BufRead, Write};

fn is_valid_positive_int(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    // No leading zero unless it's just "0", but 0 is not positive
    if s.starts_with('0') {
        return false;
    }
    // All chars must be digits
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return false;
        }
    }
    true
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    // Stock per SKU: total added units
    let mut stock: HashMap<String, i64> = HashMap::new();
    // Reserved orders: order_id -> (sku, qty)
    let mut reserved_orders: HashMap<String, (String, i64)> = HashMap::new();
    // Set of all used order ids (reserved, shipped, cancelled)
    let mut used_order_ids: HashSet<String> = HashSet::new();
    // Available quantity per SKU = stock[sku] - sum of reserved quantities for that sku
    // We'll compute this on the fly or maintain a separate map.
    // Let's maintain reserved_qty_per_sku to make available calculation easy.
    let mut reserved_qty_per_sku: HashMap<String, i64> = HashMap::new();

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
            continue;
        }

        let cmd = tokens[0];
        let result: String;

        match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    result = "ERR bad command".to_string();
                } else {
                    let sku = tokens[1].to_string();
                    let q_str = tokens[2];
                    if !is_valid_positive_int(q_str) {
                        result = "ERR qty".to_string();
                    } else {
                        let q: i64 = q_str.parse().unwrap();
                        *stock.entry(sku).or_insert(0) += q;
                        result = "OK".to_string();
                    }
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    result = "ERR bad command".to_string();
                } else {
                    let order_id = tokens[1].to_string();
                    let sku = tokens[2].to_string();
                    let q_str = tokens[3];

                    // Check order exists first
                    if used_order_ids.contains(&order_id) {
                        result = "ERR order exists".to_string();
                    } else if !is_valid_positive_int(q_str) {
                        result = "ERR qty".to_string();
                    } else if !stock.contains_key(&sku) {
                        result = "ERR unknown sku".to_string();
                    } else {
                        let q: i64 = q_str.parse().unwrap();
                        let total_stock = *stock.get(&sku).unwrap();
                        let currently_reserved = *reserved_qty_per_sku.get(&sku).unwrap_or(&0);
                        let available = total_stock - currently_reserved;
                        if q > available {
                            result = "ERR insufficient".to_string();
                        } else {
                            // Reserve it
                            reserved_orders.insert(order_id.clone(), (sku.clone(), q));
                            used_order_ids.insert(order_id);
                            *reserved_qty_per_sku.entry(sku).or_insert(0) += q;
                            result = "OK".to_string();
                        }
                    }
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    result = "ERR bad command".to_string();
                } else {
                    let order_id = tokens[1].to_string();
                    if !used_order_ids.contains(&order_id) {
                        result = "ERR unknown order".to_string();
                    } else if !reserved_orders.contains_key(&order_id) {
                        result = "ERR not reserved".to_string();
                    } else {
                        let (sku, q) = reserved_orders.remove(&order_id).unwrap();
                        // Units leave stock: reduce both stock and reserved_qty_per_sku
                        *stock.entry(sku.clone()).or_insert(0) -= q;
                        *reserved_qty_per_sku.entry(sku).or_insert(0) -= q;
                        result = "OK".to_string();
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    result = "ERR bad command".to_string();
                } else {
                    let order_id = tokens[1].to_string();
                    if !used_order_ids.contains(&order_id) {
                        result = "ERR unknown order".to_string();
                    } else if !reserved_orders.contains_key(&order_id) {
                        result = "ERR not reserved".to_string();
                    } else {
                        let (sku, q) = reserved_orders.remove(&order_id).unwrap();
                        // Units become available again: only reduce reserved_qty_per_sku
                        *reserved_qty_per_sku.entry(sku).or_insert(0) -= q;
                        result = "OK".to_string();
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    result = "ERR bad command".to_string();
                } else {
                    let sku = tokens[1].to_string();
                    if !stock.contains_key(&sku) {
                        result = "ERR unknown sku".to_string();
                    } else {
                        let total_stock = *stock.get(&sku).unwrap();
                        let reserved = *reserved_qty_per_sku.get(&sku).unwrap_or(&0);
                        let available = total_stock - reserved;
                        result = format!("{} {}", available, reserved);
                    }
                }
            }
            _ => {
                result = "ERR bad command".to_string();
            }
        }

        writeln!(out, "{}", result).unwrap();
    }
}

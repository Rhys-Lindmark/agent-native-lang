use std::collections::HashMap;
use std::io::{self, BufRead, Write};

#[derive(Clone, Copy, PartialEq)]
enum OrderState {
    Reserved,
    Shipped,
    Cancelled,
}

struct Order {
    sku: String,
    qty: u64,
    state: OrderState,
}

fn parse_qty(s: &str) -> Option<u64> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None;
    }
    if bytes[0] == b'+' || bytes[0] == b'-' {
        return None;
    }
    let mut val: u64 = 0;
    for &b in bytes {
        if b < b'0' || b > b'9' {
            return None;
        }
        let d = (b - b'0') as u64;
        val = val.checked_mul(10)?.checked_add(d)?;
    }
    if val == 0 {
        return None;
    }
    Some(val)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    // sku -> (stock, reserved)
    let mut stock: HashMap<String, (u64, u64)> = HashMap::new();
    let mut orders: HashMap<String, Order> = HashMap::new();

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

        let cmd = tokens[0];
        let result: String = match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    "ERR bad command".to_string()
                } else {
                    let sku = tokens[1];
                    match parse_qty(tokens[2]) {
                        None => "ERR qty".to_string(),
                        Some(q) => {
                            let entry = stock.entry(sku.to_string()).or_insert((0, 0));
                            entry.0 = entry.0.saturating_add(q);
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
                    if orders.contains_key(order_id) {
                        "ERR order exists".to_string()
                    } else {
                        match parse_qty(tokens[3]) {
                            None => "ERR qty".to_string(),
                            Some(q) => {
                                match stock.get_mut(sku) {
                                    None => "ERR unknown sku".to_string(),
                                    Some(entry) => {
                                        let available = entry.0.saturating_sub(entry.1);
                                        if q > available {
                                            "ERR insufficient".to_string()
                                        } else {
                                            entry.1 = entry.1.saturating_add(q);
                                            orders.insert(
                                                order_id.to_string(),
                                                Order {
                                                    sku: sku.to_string(),
                                                    qty: q,
                                                    state: OrderState::Reserved,
                                                },
                                            );
                                            "OK".to_string()
                                        }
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
                    match orders.get_mut(order_id) {
                        None => "ERR unknown order".to_string(),
                        Some(order) => {
                            if order.state != OrderState::Reserved {
                                "ERR not reserved".to_string()
                            } else {
                                order.state = OrderState::Shipped;
                                if let Some(entry) = stock.get_mut(&order.sku) {
                                    entry.0 = entry.0.saturating_sub(order.qty);
                                    entry.1 = entry.1.saturating_sub(order.qty);
                                }
                                "OK".to_string()
                            }
                        }
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let order_id = tokens[1];
                    match orders.get_mut(order_id) {
                        None => "ERR unknown order".to_string(),
                        Some(order) => {
                            if order.state != OrderState::Reserved {
                                "ERR not reserved".to_string()
                            } else {
                                order.state = OrderState::Cancelled;
                                if let Some(entry) = stock.get_mut(&order.sku) {
                                    entry.1 = entry.1.saturating_sub(order.qty);
                                }
                                "OK".to_string()
                            }
                        }
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let sku = tokens[1];
                    match stock.get(sku) {
                        None => "ERR unknown sku".to_string(),
                        Some(&(s, r)) => {
                            format!("{} {}", s.saturating_sub(r), r)
                        }
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };

        writeln!(out, "{}", result).unwrap();
    }
}

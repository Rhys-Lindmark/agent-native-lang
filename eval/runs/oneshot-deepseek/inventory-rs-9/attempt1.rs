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

struct Sku {
    stock: u64,
    reserved: u64,
}

fn parse_qty(s: &str) -> Option<u64> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        return None;
    }
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    s.parse::<u64>().ok()
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut skus: HashMap<String, Sku> = HashMap::new();
    let mut orders: HashMap<String, Order> = HashMap::new();

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let tokens: Vec<&str> = line.split_whitespace().collect();
        if tokens.is_empty() {
            continue;
        }

        let cmd = tokens[0];
        let result: String = match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    "ERR bad command".to_string()
                } else {
                    match parse_qty(tokens[2]) {
                        None => "ERR qty".to_string(),
                        Some(q) => {
                            let entry = skus.entry(tokens[1].to_string()).or_insert(Sku {
                                stock: 0,
                                reserved: 0,
                            });
                            entry.stock = entry.stock.saturating_add(q);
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
                    let sku_name = tokens[2];
                    if orders.contains_key(order_id) {
                        "ERR order exists".to_string()
                    } else {
                        match parse_qty(tokens[3]) {
                            None => "ERR qty".to_string(),
                            Some(q) => {
                                if !skus.contains_key(sku_name) {
                                    "ERR unknown sku".to_string()
                                } else {
                                    let available = {
                                        let s = &skus[sku_name];
                                        s.stock.saturating_sub(s.reserved)
                                    };
                                    if q > available {
                                        "ERR insufficient".to_string()
                                    } else {
                                        let s = skus.get_mut(sku_name).unwrap();
                                        s.reserved = s.reserved.saturating_add(q);
                                        orders.insert(
                                            order_id.to_string(),
                                            Order {
                                                sku: sku_name.to_string(),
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
            "SHIP" | "CANCEL" => {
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
                                if cmd == "SHIP" {
                                    let s = skus.get_mut(&order.sku).unwrap();
                                    s.stock = s.stock.saturating_sub(order.qty);
                                    s.reserved = s.reserved.saturating_sub(order.qty);
                                    order.state = OrderState::Shipped;
                                } else {
                                    let s = skus.get_mut(&order.sku).unwrap();
                                    s.reserved = s.reserved.saturating_sub(order.qty);
                                    order.state = OrderState::Cancelled;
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
                    match skus.get(tokens[1]) {
                        None => "ERR unknown sku".to_string(),
                        Some(s) => {
                            let available = s.stock.saturating_sub(s.reserved);
                            format!("{} {}", available, s.reserved)
                        }
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };

        let _ = writeln!(out, "{}", result);
    }
}

use std::collections::HashMap;
use std::io::{self, BufRead, Write};

#[derive(Clone, Copy, PartialEq, Eq)]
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
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    if bytes[0] < b'1' || bytes[0] > b'9' {
        return None;
    }
    for &b in &bytes[1..] {
        if b < b'0' || b > b'9' {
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
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        let tokens: Vec<&str> = trimmed.split_whitespace().collect();

        let result: String = match tokens[0] {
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
                    let sku = tokens[2];
                    let qty_str = tokens[3];
                    if orders.contains_key(order_id) {
                        "ERR order exists".to_string()
                    } else {
                        match parse_qty(qty_str) {
                            None => "ERR qty".to_string(),
                            Some(q) => match skus.get(sku) {
                                None => "ERR unknown sku".to_string(),
                                Some(s) => {
                                    let available = s.stock - s.reserved;
                                    if q > available {
                                        "ERR insufficient".to_string()
                                    } else {
                                        orders.insert(
                                            order_id.to_string(),
                                            Order {
                                                sku: sku.to_string(),
                                                qty: q,
                                                state: OrderState::Reserved,
                                            },
                                        );
                                        let s = skus.get_mut(sku).unwrap();
                                        s.reserved += q;
                                        "OK".to_string()
                                    }
                                }
                            },
                        }
                    }
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let order_id = tokens[1];
                    match orders.get(order_id) {
                        None => "ERR unknown order".to_string(),
                        Some(o) if o.state != OrderState::Reserved => {
                            "ERR not reserved".to_string()
                        }
                        Some(o) => {
                            let sku = o.sku.clone();
                            let qty = o.qty;
                            let s = skus.get_mut(&sku).unwrap();
                            s.stock -= qty;
                            s.reserved -= qty;
                            orders.get_mut(order_id).unwrap().state = OrderState::Shipped;
                            "OK".to_string()
                        }
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let order_id = tokens[1];
                    match orders.get(order_id) {
                        None => "ERR unknown order".to_string(),
                        Some(o) if o.state != OrderState::Reserved => {
                            "ERR not reserved".to_string()
                        }
                        Some(o) => {
                            let sku = o.sku.clone();
                            let qty = o.qty;
                            let s = skus.get_mut(&sku).unwrap();
                            s.reserved -= qty;
                            orders.get_mut(order_id).unwrap().state = OrderState::Cancelled;
                            "OK".to_string()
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
                        Some(s) => format!("{} {}", s.stock - s.reserved, s.reserved),
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };

        let _ = writeln!(out, "{}", result);
    }
}

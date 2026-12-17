use std::collections::HashMap;
use std::io::{self, BufRead, Write};

#[derive(Default)]
struct Sku {
    stock: u64,
    reserved: u64,
}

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
    let b = s.as_bytes();
    if b.is_empty() {
        return None;
    }
    if b[0] == b'0' {
        return None;
    }
    for &c in b {
        if !c.is_ascii_digit() {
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
                            let entry = skus.entry(tokens[1].to_string()).or_default();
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
                            Some(q) => {
                                if !skus.contains_key(sku) {
                                    "ERR unknown sku".to_string()
                                } else {
                                    let s = skus.get(sku).unwrap();
                                    let available = s.stock.saturating_sub(s.reserved);
                                    if q > available {
                                        "ERR insufficient".to_string()
                                    } else {
                                        let entry = skus.get_mut(sku).unwrap();
                                        entry.reserved = entry.reserved.saturating_add(q);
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
                            let o = orders.get_mut(order_id).unwrap();
                            let sku = o.sku.clone();
                            let qty = o.qty;
                            o.state = OrderState::Shipped;
                            let s = skus.get_mut(&sku).unwrap();
                            s.stock = s.stock.saturating_sub(qty);
                            s.reserved = s.reserved.saturating_sub(qty);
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
                            let o = orders.get_mut(order_id).unwrap();
                            let sku = o.sku.clone();
                            let qty = o.qty;
                            o.state = OrderState::Cancelled;
                            let s = skus.get_mut(&sku).unwrap();
                            s.reserved = s.reserved.saturating_sub(qty);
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
                        Some(s) => {
                            let available = s.stock.saturating_sub(s.reserved);
                            format!("{} {}", available, s.reserved)
                        }
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };

        writeln!(out, "{}", result).unwrap();
    }
}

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

    let mut stock: HashMap<String, u64> = HashMap::new();
    let mut reserved: HashMap<String, u64> = HashMap::new();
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
                            let sku = tokens[1].to_string();
                            *stock.entry(sku).or_insert(0) += q;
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
                                let total = match stock.get(sku) {
                                    Some(&v) => v,
                                    None => {
                                        out.write_all(b"ERR unknown sku\n").ok();
                                        continue;
                                    }
                                };
                                let held = *reserved.get(sku).unwrap_or(&0);
                                let available = total - held;
                                if q > available {
                                    "ERR insufficient".to_string()
                                } else {
                                    *reserved.entry(sku.to_string()).or_insert(0) += q;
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
                                let sku = order.sku.clone();
                                let q = order.qty;
                                if cmd == "SHIP" {
                                    if let Some(v) = stock.get_mut(&sku) {
                                        *v -= q;
                                    }
                                    if let Some(v) = reserved.get_mut(&sku) {
                                        *v -= q;
                                    }
                                    order.state = OrderState::Shipped;
                                } else {
                                    if let Some(v) = reserved.get_mut(&sku) {
                                        *v -= q;
                                    }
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
                    let sku = tokens[1];
                    match stock.get(sku) {
                        None => "ERR unknown sku".to_string(),
                        Some(&total) => {
                            let held = *reserved.get(sku).unwrap_or(&0);
                            format!("{} {}", total - held, held)
                        }
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };

        out.write_all(result.as_bytes()).ok();
        out.write_all(b"\n").ok();
    }
    out.flush().ok();
}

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
        // leading zero not allowed (also "0" itself is invalid since must be positive)
        return None;
    }
    if bytes[0] == b'+' || bytes[0] == b'-' {
        return None;
    }
    let mut v: u64 = 0;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        v = v.checked_mul(10)?.checked_add((b - b'0') as u64)?;
    }
    if v == 0 {
        return None;
    }
    Some(v)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    // stock: total units added per sku
    let mut stock: HashMap<String, u64> = HashMap::new();
    // reserved units per sku
    let mut reserved: HashMap<String, u64> = HashMap::new();
    // orders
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

        let result: Result<Option<String>, &'static str> = match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    Err("ERR bad command")
                } else {
                    match parse_qty(tokens[2]) {
                        None => Err("ERR qty"),
                        Some(q) => {
                            let sku = tokens[1].to_string();
                            *stock.entry(sku).or_insert(0) += q;
                            Ok(None)
                        }
                    }
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    Err("ERR bad command")
                } else {
                    let order_id = tokens[1];
                    let sku = tokens[2];
                    if orders.contains_key(order_id) {
                        Err("ERR order exists")
                    } else {
                        match parse_qty(tokens[3]) {
                            None => Err("ERR qty"),
                            Some(q) => {
                                match stock.get(sku) {
                                    None => Err("ERR unknown sku"),
                                    Some(&total) => {
                                        let res = *reserved.get(sku).unwrap_or(&0);
                                        let available = total - res;
                                        if q > available {
                                            Err("ERR insufficient")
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
                                            Ok(None)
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
                    Err("ERR bad command")
                } else {
                    let order_id = tokens[1];
                    match orders.get_mut(order_id) {
                        None => Err("ERR unknown order"),
                        Some(o) => {
                            if o.state != OrderState::Reserved {
                                Err("ERR not reserved")
                            } else {
                                o.state = OrderState::Shipped;
                                let sku = o.sku.clone();
                                let q = o.qty;
                                if let Some(s) = stock.get_mut(&sku) {
                                    *s -= q;
                                }
                                if let Some(r) = reserved.get_mut(&sku) {
                                    *r -= q;
                                }
                                Ok(None)
                            }
                        }
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    Err("ERR bad command")
                } else {
                    let order_id = tokens[1];
                    match orders.get_mut(order_id) {
                        None => Err("ERR unknown order"),
                        Some(o) => {
                            if o.state != OrderState::Reserved {
                                Err("ERR not reserved")
                            } else {
                                o.state = OrderState::Cancelled;
                                let sku = o.sku.clone();
                                let q = o.qty;
                                if let Some(r) = reserved.get_mut(&sku) {
                                    *r -= q;
                                }
                                Ok(None)
                            }
                        }
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    Err("ERR bad command")
                } else {
                    let sku = tokens[1];
                    match stock.get(sku) {
                        None => Err("ERR unknown sku"),
                        Some(&total) => {
                            let res = *reserved.get(sku).unwrap_or(&0);
                            Ok(Some(format!("{} {}", total - res, res)))
                        }
                    }
                }
            }
            _ => Err("ERR bad command"),
        };

        match result {
            Ok(None) => {
                let _ = writeln!(out, "OK");
            }
            Ok(Some(s)) => {
                let _ = writeln!(out, "{}", s);
            }
            Err(e) => {
                let _ = writeln!(out, "{}", e);
            }
        }
    }
    let _ = out.flush();
}

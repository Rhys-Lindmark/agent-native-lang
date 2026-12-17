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
        // "0" alone is not allowed (must be positive), and no leading zero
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
        let result: Result<Option<(u64, u64)>, &'static str> = match tokens[0] {
            "ADD" => {
                if tokens.len() != 3 {
                    Err("ERR bad command")
                } else {
                    match parse_qty(tokens[2]) {
                        None => Err("ERR qty"),
                        Some(q) => {
                            let e = stock.entry(tokens[1].to_string()).or_insert(0);
                            *e += q;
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
                                if !stock.contains_key(sku) {
                                    Err("ERR unknown sku")
                                } else {
                                    let total = stock[sku];
                                    let held: u64 = orders
                                        .values()
                                        .filter(|o| o.state == OrderState::Reserved && o.sku == sku)
                                        .map(|o| o.qty)
                                        .sum();
                                    let available = total - held;
                                    if q > available {
                                        Err("ERR insufficient")
                                    } else {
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
                                let e = stock.get_mut(&o.sku).unwrap();
                                *e -= o.qty;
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
                            let held: u64 = orders
                                .values()
                                .filter(|o| o.state == OrderState::Reserved && o.sku == sku)
                                .map(|o| o.qty)
                                .sum();
                            Ok(Some((total - held, held)))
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
            Ok(Some((a, r))) => {
                let _ = writeln!(out, "{} {}", a, r);
            }
            Err(msg) => {
                let _ = writeln!(out, "{}", msg);
            }
        }
    }
}

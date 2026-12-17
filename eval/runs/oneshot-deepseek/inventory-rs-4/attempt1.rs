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

    // sku -> total stock
    let mut stock: HashMap<String, u64> = HashMap::new();
    // sku -> reserved (held) units
    let mut reserved: HashMap<String, u64> = HashMap::new();
    // order id -> order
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
        let result: Result<Option<String>, &'static str> = (|| {
            match cmd {
                "ADD" => {
                    if tokens.len() != 3 {
                        return Err("ERR bad command");
                    }
                    let sku = tokens[1].to_string();
                    let q = match parse_qty(tokens[2]) {
                        Some(q) => q,
                        None => return Err("ERR qty"),
                    };
                    *stock.entry(sku).or_insert(0) += q;
                    Ok(None)
                }
                "RESERVE" => {
                    if tokens.len() != 4 {
                        return Err("ERR bad command");
                    }
                    let order_id = tokens[1].to_string();
                    let sku = tokens[2].to_string();
                    if orders.contains_key(&order_id) {
                        return Err("ERR order exists");
                    }
                    let q = match parse_qty(tokens[3]) {
                        Some(q) => q,
                        None => return Err("ERR qty"),
                    };
                    let total = match stock.get(&sku) {
                        Some(&t) => t,
                        None => return Err("ERR unknown sku"),
                    };
                    let held = *reserved.get(&sku).unwrap_or(&0);
                    let avail = total.saturating_sub(held);
                    if q > avail {
                        return Err("ERR insufficient");
                    }
                    *reserved.entry(sku.clone()).or_insert(0) += q;
                    orders.insert(
                        order_id,
                        Order {
                            sku,
                            qty: q,
                            state: OrderState::Reserved,
                        },
                    );
                    Ok(None)
                }
                "SHIP" | "CANCEL" => {
                    if tokens.len() != 2 {
                        return Err("ERR bad command");
                    }
                    let order_id = tokens[1];
                    let order = match orders.get_mut(order_id) {
                        Some(o) => o,
                        None => return Err("ERR unknown order"),
                    };
                    if order.state != OrderState::Reserved {
                        return Err("ERR not reserved");
                    }
                    let sku = order.sku.clone();
                    let q = order.qty;
                    let held = reserved.get_mut(&sku).unwrap();
                    *held -= q;
                    if cmd == "SHIP" {
                        let total = stock.get_mut(&sku).unwrap();
                        *total -= q;
                        order.state = OrderState::Shipped;
                    } else {
                        order.state = OrderState::Cancelled;
                    }
                    Ok(None)
                }
                "STOCK" => {
                    if tokens.len() != 2 {
                        return Err("ERR bad command");
                    }
                    let sku = tokens[1];
                    let total = match stock.get(sku) {
                        Some(&t) => t,
                        None => return Err("ERR unknown sku"),
                    };
                    let held = *reserved.get(sku).unwrap_or(&0);
                    let avail = total.saturating_sub(held);
                    Ok(Some(format!("{} {}", avail, held)))
                }
                _ => Err("ERR bad command"),
            }
        })();

        match result {
            Ok(Some(s)) => {
                let _ = writeln!(out, "{}", s);
            }
            Ok(None) => {
                let _ = writeln!(out, "OK");
            }
            Err(e) => {
                let _ = writeln!(out, "{}", e);
            }
        }
    }
}

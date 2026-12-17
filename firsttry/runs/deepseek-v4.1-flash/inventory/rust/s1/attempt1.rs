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
        match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    let _ = writeln!(out, "ERR bad command");
                    continue;
                }
                let sku = tokens[1];
                let qty = match parse_qty(tokens[2]) {
                    Some(q) => q,
                    None => {
                        let _ = writeln!(out, "ERR qty");
                        continue;
                    }
                };
                *stock.entry(sku.to_string()).or_insert(0) += qty;
                let _ = writeln!(out, "OK");
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    let _ = writeln!(out, "ERR bad command");
                    continue;
                }
                let order_id = tokens[1];
                let sku = tokens[2];
                let qty_str = tokens[3];

                if orders.contains_key(order_id) {
                    let _ = writeln!(out, "ERR order exists");
                    continue;
                }
                let qty = match parse_qty(qty_str) {
                    Some(q) => q,
                    None => {
                        let _ = writeln!(out, "ERR qty");
                        continue;
                    }
                };
                let total = match stock.get(sku) {
                    Some(&t) => t,
                    None => {
                        let _ = writeln!(out, "ERR unknown sku");
                        continue;
                    }
                };
                let held = reserved.get(sku).copied().unwrap_or(0);
                let available = total - held;
                if qty > available {
                    let _ = writeln!(out, "ERR insufficient");
                    continue;
                }
                *reserved.entry(sku.to_string()).or_insert(0) += qty;
                orders.insert(
                    order_id.to_string(),
                    Order {
                        sku: sku.to_string(),
                        qty,
                        state: OrderState::Reserved,
                    },
                );
                let _ = writeln!(out, "OK");
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    let _ = writeln!(out, "ERR bad command");
                    continue;
                }
                let order_id = tokens[1];
                let (sku, qty, state) = match orders.get(order_id) {
                    Some(o) => (o.sku.clone(), o.qty, o.state),
                    None => {
                        let _ = writeln!(out, "ERR unknown order");
                        continue;
                    }
                };
                if state != OrderState::Reserved {
                    let _ = writeln!(out, "ERR not reserved");
                    continue;
                }
                if let Some(s) = stock.get_mut(&sku) {
                    *s -= qty;
                }
                if let Some(r) = reserved.get_mut(&sku) {
                    *r -= qty;
                }
                if let Some(o) = orders.get_mut(order_id) {
                    o.state = OrderState::Shipped;
                }
                let _ = writeln!(out, "OK");
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    let _ = writeln!(out, "ERR bad command");
                    continue;
                }
                let order_id = tokens[1];
                let (sku, qty, state) = match orders.get(order_id) {
                    Some(o) => (o.sku.clone(), o.qty, o.state),
                    None => {
                        let _ = writeln!(out, "ERR unknown order");
                        continue;
                    }
                };
                if state != OrderState::Reserved {
                    let _ = writeln!(out, "ERR not reserved");
                    continue;
                }
                if let Some(r) = reserved.get_mut(&sku) {
                    *r -= qty;
                }
                if let Some(o) = orders.get_mut(order_id) {
                    o.state = OrderState::Cancelled;
                }
                let _ = writeln!(out, "OK");
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    let _ = writeln!(out, "ERR bad command");
                    continue;
                }
                let sku = tokens[1];
                let total = match stock.get(sku) {
                    Some(&t) => t,
                    None => {
                        let _ = writeln!(out, "ERR unknown sku");
                        continue;
                    }
                };
                let held = reserved.get(sku).copied().unwrap_or(0);
                let _ = writeln!(out, "{} {}", total - held, held);
            }
            _ => {
                let _ = writeln!(out, "ERR bad command");
            }
        }
    }
}

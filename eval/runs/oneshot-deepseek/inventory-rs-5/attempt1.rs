use std::collections::HashMap;
use std::io::{self, BufRead, Write};

enum OrderState {
    Reserved { sku: String, qty: u64 },
    Shipped,
    Cancelled,
}

struct Stock {
    total: u64,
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
    if !bytes.iter().all(|b| b.is_ascii_digit()) {
        return None;
    }
    s.parse::<u64>().ok()
}

fn main() {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());
    let mut stocks: HashMap<String, Stock> = HashMap::new();
    let mut orders: HashMap<String, OrderState> = HashMap::new();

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
                            let entry = stocks
                                .entry(tokens[1].to_string())
                                .or_insert(Stock { total: 0, reserved: 0 });
                            entry.total += q;
                            "OK".to_string()
                        }
                    }
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    "ERR bad command".to_string()
                } else {
                    let order = tokens[1];
                    let sku = tokens[2];
                    if orders.contains_key(order) {
                        "ERR order exists".to_string()
                    } else {
                        match parse_qty(tokens[3]) {
                            None => "ERR qty".to_string(),
                            Some(q) => match stocks.get(sku) {
                                None => "ERR unknown sku".to_string(),
                                Some(st) => {
                                    let available = st.total - st.reserved;
                                    if q > available {
                                        "ERR insufficient".to_string()
                                    } else {
                                        orders.insert(
                                            order.to_string(),
                                            OrderState::Reserved {
                                                sku: sku.to_string(),
                                                qty: q,
                                            },
                                        );
                                        if let Some(st) = stocks.get_mut(sku) {
                                            st.reserved += q;
                                        }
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
                    let order = tokens[1];
                    match orders.get(order) {
                        None => "ERR unknown order".to_string(),
                        Some(OrderState::Shipped) | Some(OrderState::Cancelled) => {
                            "ERR not reserved".to_string()
                        }
                        Some(OrderState::Reserved { .. }) => {
                            if let Some(OrderState::Reserved { sku, qty }) =
                                orders.remove(order)
                            {
                                if let Some(st) = stocks.get_mut(&sku) {
                                    st.reserved -= qty;
                                    st.total -= qty;
                                }
                            }
                            orders.insert(order.to_string(), OrderState::Shipped);
                            "OK".to_string()
                        }
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    let order = tokens[1];
                    match orders.get(order) {
                        None => "ERR unknown order".to_string(),
                        Some(OrderState::Shipped) | Some(OrderState::Cancelled) => {
                            "ERR not reserved".to_string()
                        }
                        Some(OrderState::Reserved { .. }) => {
                            if let Some(OrderState::Reserved { sku, qty }) =
                                orders.remove(order)
                            {
                                if let Some(st) = stocks.get_mut(&sku) {
                                    st.reserved -= qty;
                                }
                            }
                            orders.insert(order.to_string(), OrderState::Cancelled);
                            "OK".to_string()
                        }
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    "ERR bad command".to_string()
                } else {
                    match stocks.get(tokens[1]) {
                        None => "ERR unknown sku".to_string(),
                        Some(st) => {
                            format!("{} {}", st.total - st.reserved, st.reserved)
                        }
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };
        let _ = writeln!(out, "{}", result);
    }
    let _ = out.flush();
}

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
    if !bytes.iter().all(|b| b.is_ascii_digit()) {
        return None;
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
        let result = handle(&tokens, &mut stock, &mut reserved, &mut orders);
        let _ = writeln!(out, "{}", result);
    }
}

fn handle(
    tokens: &[&str],
    stock: &mut HashMap<String, u64>,
    reserved: &mut HashMap<String, u64>,
    orders: &mut HashMap<String, Order>,
) -> String {
    let cmd = tokens[0];
    match cmd {
        "ADD" => {
            if tokens.len() != 3 {
                return "ERR bad command".to_string();
            }
            let sku = tokens[1];
            let qty = match parse_qty(tokens[2]) {
                Some(q) => q,
                None => return "ERR qty".to_string(),
            };
            *stock.entry(sku.to_string()).or_insert(0) += qty;
            "OK".to_string()
        }
        "RESERVE" => {
            if tokens.len() != 4 {
                return "ERR bad command".to_string();
            }
            let order_id = tokens[1];
            let sku = tokens[2];
            if orders.contains_key(order_id) {
                return "ERR order exists".to_string();
            }
            let qty = match parse_qty(tokens[3]) {
                Some(q) => q,
                None => return "ERR qty".to_string(),
            };
            let total = match stock.get(sku) {
                Some(t) => *t,
                None => return "ERR unknown sku".to_string(),
            };
            let held = *reserved.get(sku).unwrap_or(&0);
            let available = total - held;
            if qty > available {
                return "ERR insufficient".to_string();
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
            "OK".to_string()
        }
        "SHIP" => {
            if tokens.len() != 2 {
                return "ERR bad command".to_string();
            }
            let order_id = tokens[1];
            let order = match orders.get_mut(order_id) {
                Some(o) => o,
                None => return "ERR unknown order".to_string(),
            };
            if order.state != OrderState::Reserved {
                return "ERR not reserved".to_string();
            }
            order.state = OrderState::Shipped;
            let sku = order.sku.clone();
            let qty = order.qty;
            if let Some(s) = stock.get_mut(&sku) {
                *s -= qty;
            }
            if let Some(r) = reserved.get_mut(&sku) {
                *r -= qty;
            }
            "OK".to_string()
        }
        "CANCEL" => {
            if tokens.len() != 2 {
                return "ERR bad command".to_string();
            }
            let order_id = tokens[1];
            let order = match orders.get_mut(order_id) {
                Some(o) => o,
                None => return "ERR unknown order".to_string(),
            };
            if order.state != OrderState::Reserved {
                return "ERR not reserved".to_string();
            }
            order.state = OrderState::Cancelled;
            let sku = order.sku.clone();
            let qty = order.qty;
            if let Some(r) = reserved.get_mut(&sku) {
                *r -= qty;
            }
            "OK".to_string()
        }
        "STOCK" => {
            if tokens.len() != 2 {
                return "ERR bad command".to_string();
            }
            let sku = tokens[1];
            let total = match stock.get(sku) {
                Some(t) => *t,
                None => return "ERR unknown sku".to_string(),
            };
            let held = *reserved.get(sku).unwrap_or(&0);
            let available = total - held;
            format!("{} {}", available, held)
        }
        _ => "ERR bad command".to_string(),
    }
}

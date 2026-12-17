use std::collections::HashMap;
use std::io::{self, BufRead, Write};

struct Order {
    sku: String,
    qty: u64,
    active: bool, // true = reserved, false = shipped or cancelled
    exists: bool, // always true if in map
}

fn parse_qty(s: &str) -> Option<u64> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    if bytes[0] == b'0' {
        // "0" alone is invalid (must be positive), and "05" invalid
        return None;
    }
    if !bytes[0].is_ascii_digit() {
        return None;
    }
    let mut val: u64 = 0;
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
        let d = (b - b'0') as u64;
        val = val.checked_mul(10)?.checked_add(d)?;
    }
    if val == 0 {
        return None;
    }
    Some(val)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut stock: HashMap<String, u64> = HashMap::new();
    let mut reserved: HashMap<String, u64> = HashMap::new(); // sku -> total reserved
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
                    let order_id = tokens[1].to_string();
                    let sku = tokens[2].to_string();
                    if orders.contains_key(&order_id) {
                        "ERR order exists".to_string()
                    } else {
                        match parse_qty(tokens[3]) {
                            None => "ERR qty".to_string(),
                            Some(q) => {
                                if !stock.contains_key(&sku) {
                                    "ERR unknown sku".to_string()
                                } else {
                                    let total = *stock.get(&sku).unwrap();
                                    let res = *reserved.get(&sku).unwrap_or(&0);
                                    let avail = total - res;
                                    if q > avail {
                                        "ERR insufficient".to_string()
                                    } else {
                                        *reserved.entry(sku.clone()).or_insert(0) += q;
                                        orders.insert(
                                            order_id,
                                            Order {
                                                sku,
                                                qty: q,
                                                active: true,
                                                exists: true,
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
                    let order_id = tokens[1].to_string();
                    match orders.get_mut(&order_id) {
                        None => "ERR unknown order".to_string(),
                        Some(o) => {
                            if !o.active {
                                "ERR not reserved".to_string()
                            } else {
                                o.active = false;
                                let sku = o.sku.clone();
                                let q = o.qty;
                                if cmd == "SHIP" {
                                    let s = stock.get_mut(&sku).unwrap();
                                    *s -= q;
                                    let r = reserved.get_mut(&sku).unwrap();
                                    *r -= q;
                                } else {
                                    let r = reserved.get_mut(&sku).unwrap();
                                    *r -= q;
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
                            let res = *reserved.get(sku).unwrap_or(&0);
                            let avail = total - res;
                            format!("{} {}", avail, res)
                        }
                    }
                }
            }
            _ => "ERR bad command".to_string(),
        };
        writeln!(out, "{}", result).unwrap();
    }
}

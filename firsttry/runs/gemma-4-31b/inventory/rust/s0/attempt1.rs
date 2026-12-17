use std::collections::HashMap;
use std::io::{self, BufRead};

struct Order {
    sku: String,
    qty: u64,
}

fn is_valid_qty(s: &str) -> bool {
    if s.is_empty() { return false; }
    if s.starts_with('0') { return false; }
    if s.starts_with('+') || s.starts_with('-') { return false; }
    s.chars().all(|c| c.is_ascii_digit()) && s.parse::<u64>().is_ok() && s.parse::<u64>().unwrap() > 0
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // stock: sku -> total units physically in warehouse
    let mut stock: HashMap<String, u64> = HashMap::new();
    // reserved: order_id -> Order details
    let mut reserved: HashMap<String, Order> = HashMap::new();
    // used_ids: order_id -> bool (true if it was reserved and then shipped/cancelled)
    let mut used_ids: HashMap<String, bool> = HashMap::new();

    while let Some(Ok(line)) = lines.next() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }

        let tokens: Vec<&str> = trimmed.split_whitespace().collect();
        if tokens.is_empty() {
            continue;
        }

        match tokens[0] {
            "ADD" => {
                if tokens.len() != 3 {
                    println!("ERR bad command");
                } else if !is_valid_qty(tokens[2]) {
                    println!("ERR qty");
                } else {
                    let sku = tokens[1].to_string();
                    let qty: u64 = tokens[2].parse().unwrap();
                    *stock.entry(sku).or_insert(0) += qty;
                    println!("OK");
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    println!("ERR bad command");
                } else {
                    let order_id = tokens[1].to_string();
                    let sku = tokens[2].to_string();
                    let qty_str = tokens[3];

                    if used_ids.contains_key(&order_id) || reserved.contains_key(&order_id) {
                        println!("ERR order exists");
                    } else if !is_valid_qty(qty_str) {
                        println!("ERR qty");
                    } else if !stock.contains_key(&sku) {
                        println!("ERR unknown sku");
                    } else {
                        let qty: u64 = qty_str.parse().unwrap();
                        // Calculate available = total stock - sum of all current reservations for this sku
                        let mut reserved_for_sku = 0;
                        for res in reserved.values() {
                            if res.sku == sku {
                                reserved_for_sku += res.qty;
                            }
                        }
                        let available = stock.get(&sku).unwrap() - reserved_for_sku;

                        if qty > available {
                            println!("ERR insufficient");
                        } else {
                            reserved.insert(order_id, Order { sku, qty });
                            println!("OK");
                        }
                    }
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                } else {
                    let order_id = tokens[1];
                    if !used_ids.contains_key(order_id) && !reserved.contains_key(order_id) {
                        println!("ERR unknown order");
                    } else if let Some(order) = reserved.remove(order_id) {
                        if let Some(s_qty) = stock.get_mut(&order.sku) {
                            *s_qty -= order.qty;
                        }
                        used_ids.insert(order_id.to_string(), true);
                        println!("OK");
                    } else {
                        println!("ERR not reserved");
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                } else {
                    let order_id = tokens[1];
                    if !used_ids.contains_key(order_id) && !reserved.contains_key(order_id) {
                        println!("ERR unknown order");
                    } else if let Some(_order) = reserved.remove(order_id) {
                        used_ids.insert(order_id.to_string(), true);
                        println!("OK");
                    } else {
                        println!("ERR not reserved");
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                } else {
                    let sku = tokens[1];
                    if let Some(&total) = stock.get(sku) {
                        let mut reserved_qty = 0;
                        for res in reserved.values() {
                            if res.sku == sku {
                                reserved_qty += res.qty;
                            }
                        }
                        println!("{} {}", total - reserved_qty, reserved_qty);
                    } else {
                        println!("ERR unknown sku");
                    }
                }
            }
            _ => {
                println!("ERR bad command");
            }
        }
    }
}

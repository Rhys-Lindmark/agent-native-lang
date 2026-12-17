use std::collections::{HashMap, HashSet};
use std::io::{self, BufRead};

struct Order {
    sku: String,
    qty: u64,
}

fn is_valid_qty(s: &str) -> Option<u64> {
    if s.is_empty() { return None; }
    if s.starts_with('0') { return None; }
    // Ensure only digits and no signs
    if !s.chars().all(|c| c.is_ascii_digit()) { return None; }
    s.parse::<u64>().ok().filter(|&n| n > 0)
}

fn main() {
    let stdin = io::stdin();
    let reader = stdin.lock();

    let mut stock: HashMap<String, u64> = HashMap::new();
    let mut reserved_orders: HashMap<String, Order> = HashMap::new();
    let mut used_orders: HashSet<String> = HashSet::new();

    for line in reader.lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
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
                } else {
                    let sku = tokens[1].to_string();
                    match is_valid_qty(tokens[2]) {
                        Some(q) => {
                            *stock.entry(sku).or_insert(0) += q;
                            println!("OK");
                        }
                        None => println!("ERR qty"),
                    }
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    println!("ERR bad command");
                } else {
                    let order_id = tokens[1].to_string();
                    let sku = tokens[2].to_string();
                    let q_str = tokens[3];

                    if used_orders.contains(&order_id) {
                        println!("ERR order exists");
                    } else if let None = is_valid_qty(q_str) {
                        println!("ERR qty");
                    } else {
                        let q = is_valid_qty(q_str).unwrap();
                        if !stock.contains_key(&sku) {
                            println!("ERR unknown sku");
                        } else {
                            let total_stock = stock[&sku];
                            let reserved_sum: u64 = reserved_orders.values()
                                .filter(|o| o.sku == sku)
                                .map(|o| o.qty)
                                .sum();
                            
                            if q > (total_stock - reserved_sum) {
                                println!("ERR insufficient");
                            } else {
                                reserved_orders.insert(order_id.clone(), Order { sku, qty: q });
                                used_orders.insert(order_id);
                                println!("OK");
                            }
                        }
                    }
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                } else {
                    let order_id = tokens[1];
                    if !used_orders.contains(order_id) {
                        println!("ERR unknown order");
                    } else if let Some(order) = reserved_orders.remove(order_id) {
                        // Subtract from total stock
                        if let Some(val) = stock.get_mut(&order.sku) {
                            *val -= order.qty;
                        }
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
                    if !used_orders.contains(order_id) {
                        println!("ERR unknown order");
                    } else if let Some(_order) = reserved_orders.remove(order_id) {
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
                        let reserved_sum: u64 = reserved_orders.values()
                            .filter(|o| o.sku == sku)
                            .map(|o| o.qty)
                            .sum();
                        println!("{} {}", total - reserved_sum, reserved_sum);
                    } else {
                        println!("ERR unknown sku");
                    }
                }
            }
            _ => println!("ERR bad command"),
        }
    }
}

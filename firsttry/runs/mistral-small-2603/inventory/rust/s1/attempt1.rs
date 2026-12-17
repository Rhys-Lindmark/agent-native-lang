use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut stocks: HashMap<String, u64> = HashMap::new();
    let mut reserved: HashMap<String, HashMap<String, u64>> = HashMap::new();
    let mut shipped: HashMap<String, bool> = HashMap::new();

    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() {
            continue;
        }
        let tokens: Vec<&str> = line.split_whitespace().collect();
        let cmd = tokens[0];

        match cmd {
            "ADD" => {
                if tokens.len() != 3 {
                    println!("ERR bad command");
                    continue;
                }
                let sku = tokens[1];
                let qty = tokens[2];
                if !is_valid_qty(qty) {
                    println!("ERR qty");
                    continue;
                }
                let qty_num: u64 = qty.parse().unwrap();
                *stocks.entry(sku.to_string()).or_insert(0) += qty_num;
                println!("OK");
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    println!("ERR bad command");
                    continue;
                }
                let order = tokens[1];
                let sku = tokens[2];
                let qty = tokens[3];

                if reserved.contains_key(order) || shipped.contains_key(order) {
                    println!("ERR order exists");
                    continue;
                }
                if !is_valid_qty(qty) {
                    println!("ERR qty");
                    continue;
                }
                let qty_num: u64 = qty.parse().unwrap();
                if !stocks.contains_key(sku) {
                    println!("ERR unknown sku");
                    continue;
                }
                if qty_num > stocks[sku] {
                    println!("ERR insufficient");
                    continue;
                }
                *stocks.get_mut(sku).unwrap() -= qty_num;
                reserved.entry(order.to_string())
                    .or_insert_with(HashMap::new)
                    .insert(sku.to_string(), qty_num);
                println!("OK");
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                    continue;
                }
                let order = tokens[1];
                if !reserved.contains_key(order) {
                    println!("ERR unknown order");
                    continue;
                }
                if !reserved[order].is_empty() {
                    // Mark order as shipped by moving from reserved to shipped
                    shipped.insert(order.to_string(), true);
                    reserved.remove(order);
                    println!("OK");
                } else {
                    println!("ERR not reserved");
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                    continue;
                }
                let order = tokens[1];
                if !reserved.contains_key(order) && !shipped.contains_key(order) {
                    println!("ERR unknown order");
                    continue;
                }
                if reserved.contains_key(order) {
                    // Return reserved quantities to stock
                    let order_reservations = reserved.remove(order).unwrap();
                    for (sku, qty) in order_reservations {
                        *stocks.entry(sku).or_insert(0) += qty;
                    }
                    println!("OK");
                } else {
                    println!("ERR not reserved");
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    println!("ERR bad command");
                    continue;
                }
                let sku = tokens[1];
                if !stocks.contains_key(sku) {
                    println!("ERR unknown sku");
                    continue;
                }
                let total_reserved: u64 = reserved.values()
                    .flat_map(|order| order.get(sku))
                    .sum();
                let available = stocks[sku] - total_reserved;
                println!("{} {}", available, total_reserved);
            }
            _ => println!("ERR bad command"),
        }
    }
}

fn is_valid_qty(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    if s.starts_with('0') && s.len() > 1 {
        return false;
    }
    s.chars().all(|c| c.is_ascii_digit())
}

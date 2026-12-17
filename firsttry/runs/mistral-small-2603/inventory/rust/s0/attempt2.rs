use std::collections::HashMap;
use std::io::{self, BufRead};

#[derive(Debug, Default)]
struct Warehouse {
    stock: HashMap<String, i32>,
    reserved: HashMap<String, (String, i32)>, // order -> (sku, qty)
    shipped_cancelled: HashMap<String, ()>,    // order id
}

fn main() {
    let stdin = io::stdin();
    let mut warehouse = Warehouse::default();

    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() {
            continue;
        }

        let tokens: Vec<&str> = line.split_whitespace().collect();
        let result = match tokens[0] {
            "ADD" => {
                if tokens.len() != 3 {
                    Err("bad command")
                } else {
                    let qty = match tokens[2].parse::<i32>() {
                        Ok(q) if q > 0 => q,
                        _ => return println!("ERR qty"),
                    };
                    warehouse.add(tokens[1].to_string(), qty);
                    println!("OK");
                    continue;
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    Err("bad command")
                } else {
                    if warehouse.reserved.contains_key(tokens[1]) || warehouse.shipped_cancelled.contains_key(tokens[1]) {
                        println!("ERR order exists");
                        continue;
                    }
                    let qty = match tokens[3].parse::<i32>() {
                        Ok(q) if q > 0 => q,
                        _ => {
                            println!("ERR qty");
                            continue;
                        }
                    };
                    if !warehouse.stock.contains_key(tokens[2]) {
                        println!("ERR unknown sku");
                        continue;
                    }
                    if !warehouse.reserve(tokens[1].to_string(), tokens[2].to_string(), qty) {
                        println!("ERR insufficient");
                        continue;
                    }
                    println!("OK");
                    continue;
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    Err("bad command")
                } else {
                    if !warehouse.reserved.contains_key(tokens[1]) {
                        println!("ERR unknown order");
                        continue;
                    }
                    if !warehouse.ship(tokens[1].to_string()) {
                        println!("ERR not reserved");
                        continue;
                    }
                    println!("OK");
                    continue;
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    Err("bad command")
                } else {
                    if !warehouse.reserved.contains_key(tokens[1]) {
                        println!("ERR unknown order");
                        continue;
                    }
                    if !warehouse.cancel(tokens[1].to_string()) {
                        println!("ERR not reserved");
                        continue;
                    }
                    println!("OK");
                    continue;
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    Err("bad command")
                } else {
                    if !warehouse.stock.contains_key(tokens[1]) {
                        println!("ERR unknown sku");
                        continue;
                    }
                    println!("{} {}", warehouse.available(tokens[1]), warehouse.reserved_qty(tokens[1]));
                    continue;
                }
            }
            _ => Err("bad command"),
        };

        match result {
            Ok(()) => println!("OK"),
            Err(msg) => println!("ERR {}", msg),
        }
    }
}

impl Warehouse {
    fn add(&mut self, sku: String, qty: i32) {
        *self.stock.entry(sku).or_insert(0) += qty;
    }

    fn reserve(&mut self, order: String, sku: String, qty: i32) -> bool {
        let available = self.available(&sku);
        if available >= qty {
            *self.stock.get_mut(&sku).unwrap() -= qty;
            self.reserved.insert(order, (sku, qty));
            true
        } else {
            false
        }
    }

    fn ship(&mut self, order: String) -> bool {
        if let Some((sku, qty)) = self.reserved.remove(&order) {
            self.shipped_cancelled.insert(order, ());
            *self.stock.get_mut(&sku).unwrap() += qty;
            true
        } else {
            false
        }
    }

    fn cancel(&mut self, order: String) -> bool {
        if let Some((sku, qty)) = self.reserved.remove(&order) {
            *self.stock.get_mut(&sku).unwrap() += qty;
            true
        } else {
            false
        }
    }

    fn available(&self, sku: &str) -> i32 {
        self.stock.get(sku).copied().unwrap_or(0) - self.reserved_qty(sku)
    }

    fn reserved_qty(&self, sku: &str) -> i32 {
        self.reserved
            .values()
            .filter(|(s, _)| s == sku)
            .map(|(_, qty)| *qty)
            .sum()
    }
}

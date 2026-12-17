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
                        _ => return Err("qty"),
                    };
                    warehouse.add(tokens[1].to_string(), qty);
                    Ok(())
                }
            }
            "RESERVE" => {
                if tokens.len() != 4 {
                    Err("bad command")
                } else {
                    if warehouse.reserved.contains_key(tokens[1]) || warehouse.shipped_cancelled.contains_key(tokens[1]) {
                        Err("order exists")
                    } else {
                        let qty = match tokens[3].parse::<i32>() {
                            Ok(q) if q > 0 => q,
                            _ => return Err("qty"),
                        };
                        if !warehouse.stock.contains_key(tokens[2]) {
                            Err("unknown sku")
                        } else {
                            if warehouse.reserve(tokens[1].to_string(), tokens[2].to_string(), qty) {
                                Ok(())
                            } else {
                                Err("insufficient")
                            }
                        }
                    }
                }
            }
            "SHIP" => {
                if tokens.len() != 2 {
                    Err("bad command")
                } else {
                    if !warehouse.reserved.contains_key(tokens[1]) {
                        Err("unknown order")
                    } else if warehouse.ship(tokens[1].to_string()) {
                        Ok(())
                    } else {
                        Err("not reserved")
                    }
                }
            }
            "CANCEL" => {
                if tokens.len() != 2 {
                    Err("bad command")
                } else {
                    if !warehouse.reserved.contains_key(tokens[1]) {
                        Err("unknown order")
                    } else if warehouse.cancel(tokens[1].to_string()) {
                        Ok(())
                    } else {
                        Err("not reserved")
                    }
                }
            }
            "STOCK" => {
                if tokens.len() != 2 {
                    Err("bad command")
                } else {
                    if !warehouse.stock.contains_key(tokens[1]) {
                        Err("unknown sku")
                    } else {
                        Ok(())
                    }
                }
            }
            _ => Err("bad command"),
        };

        match result {
            Ok(()) => match tokens[0] {
                "STOCK" => {
                    let sku = tokens[1].to_string();
                    println!("{} {}", warehouse.available(&sku), warehouse.reserved_qty(&sku));
                }
                _ => println!("OK"),
            },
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

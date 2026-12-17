use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Default)]
struct Sku {
    stock: u64,
    held: u64,
}

struct Order {
    sku: String,
    qty: u64,
    reserved: bool,
}

// Q must be a positive integer with no sign and no leading zero.
// Values beyond u64 saturate (they are still valid integers).
fn parse_qty(s: &str) -> Option<u64> {
    let b = s.as_bytes();
    if b.is_empty() || !b.iter().all(|c| c.is_ascii_digit()) {
        return None;
    }
    if b[0] == b'0' {
        return None;
    }
    let mut v: u64 = 0;
    for &c in b {
        v = v.saturating_mul(10).saturating_add((c - b'0') as u64);
    }
    Some(v)
}

fn run(t: &[&str], skus: &mut HashMap<String, Sku>, orders: &mut HashMap<String, Order>) -> String {
    match (t[0], t.len()) {
        ("ADD", 3) => {
            let q = match parse_qty(t[2]) {
                Some(q) => q,
                None => return "ERR qty".to_string(),
            };
            let s = skus.entry(t[1].to_string()).or_default();
            s.stock = s.stock.saturating_add(q);
            "OK".to_string()
        }
        ("RESERVE", 4) => {
            if orders.contains_key(t[1]) {
                return "ERR order exists".to_string();
            }
            let q = match parse_qty(t[3]) {
                Some(q) => q,
                None => return "ERR qty".to_string(),
            };
            let s = match skus.get_mut(t[2]) {
                Some(s) => s,
                None => return "ERR unknown sku".to_string(),
            };
            let avail = s.stock.saturating_sub(s.held);
            if q > avail {
                return "ERR insufficient".to_string();
            }
            s.held = s.held.saturating_add(q);
            orders.insert(
                t[1].to_string(),
                Order { sku: t[2].to_string(), qty: q, reserved: true },
            );
            "OK".to_string()
        }
        ("SHIP", 2) | ("CANCEL", 2) => {
            let ship = t[0] == "SHIP";
            let o = match orders.get_mut(t[1]) {
                Some(o) => o,
                None => return "ERR unknown order".to_string(),
            };
            if !o.reserved {
                return "ERR not reserved".to_string();
            }
            o.reserved = false;
            if let Some(s) = skus.get_mut(&o.sku) {
                s.held = s.held.saturating_sub(o.qty);
                if ship {
                    s.stock = s.stock.saturating_sub(o.qty);
                }
            }
            "OK".to_string()
        }
        ("STOCK", 2) => match skus.get(t[1]) {
            Some(s) => format!("{} {}", s.stock.saturating_sub(s.held), s.held),
            None => "ERR unknown sku".to_string(),
        },
        _ => "ERR bad command".to_string(),
    }
}

fn main() {
    let mut input = String::new();
    let _ = io::stdin().read_to_string(&mut input);

    let mut skus: HashMap<String, Sku> = HashMap::new();
    let mut orders: HashMap<String, Order> = HashMap::new();
    let mut out = String::new();

    for line in input.lines() {
        let tokens: Vec<&str> = line.split_whitespace().collect();
        if tokens.is_empty() {
            continue;
        }
        out.push_str(&run(&tokens, &mut skus, &mut orders));
        out.push('\n');
    }

    let stdout = io::stdout();
    let mut lock = stdout.lock();
    let _ = lock.write_all(out.as_bytes());
    let _ = lock.flush();
}

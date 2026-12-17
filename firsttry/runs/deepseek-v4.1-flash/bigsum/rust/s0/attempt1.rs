use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        let _ = writeln!(io::stdout(), "ERR");
        return;
    }

    let mut total: i128 = 0;
    let mut prefix: i128 = 0;
    let mut max_prefix: i128 = 0;

    for line in input.lines() {
        let s = line.trim();
        if s.is_empty() {
            continue;
        }
        match s.parse::<i128>() {
            Ok(x) => {
                total += x;
                prefix += x;
                if prefix > max_prefix {
                    max_prefix = prefix;
                }
            }
            Err(_) => {
                let _ = writeln!(io::stdout(), "ERR");
                return;
            }
        }
    }

    let stdout = io::stdout();
    let mut out = stdout.lock();
    let _ = writeln!(out, "{}", total);
    let _ = writeln!(out, "{}", max_prefix);
}

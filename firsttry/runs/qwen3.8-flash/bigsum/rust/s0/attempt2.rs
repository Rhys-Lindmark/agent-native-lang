use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    // read_to_string returns Result<usize, io::Error>
    // We can just unwrap_or(0) to ignore errors in reading (e.g. empty input)
    // Or better, handle it properly. Since we want to exit 0 always, 
    // if reading fails completely, we might have no data.
    // Let's use .unwrap_or(0) which expects a usize default.
    let _ = io::stdin().read_to_string(&mut input).unwrap_or(0);

    let mut total_sum: i128 = 0;
    let mut current_prefix_sum: i128 = 0;
    let mut max_prefix_sum: i128 = 0;

    for line in input.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() {
            continue;
        }
        
        match trimmed.parse::<i128>() {
            Ok(x) => {
                total_sum += x;
                current_prefix_sum += x;
                if current_prefix_sum > max_prefix_sum {
                    max_prefix_sum = current_prefix_sum;
                }
            },
            Err(_) => {
                println!("ERR");
                return;
            }
        }
    }

    println!("{}", total_sum);
    println!("{}", max_prefix_sum);
}

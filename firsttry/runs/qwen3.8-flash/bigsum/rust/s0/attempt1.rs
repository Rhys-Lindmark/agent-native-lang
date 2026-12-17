use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap_or(());

    // We need arbitrary precision arithmetic because the sum can exceed 64 bits.
    // Since we are limited to standard library only, we implement a simple
    // big integer addition/subtraction using strings or vectors of digits.
    // However, Rust's i128 might not be enough if there are many numbers and they are large.
    // |x| <= 10^18, up to 100,000 numbers.
    // Max absolute sum: 100,000 * 10^18 = 10^23.
    // i128 max is approx 1.7 * 10^38. So i128 is sufficient!
    // Let's verify: 2^127 - 1 ≈ 1.7e38. 10^23 << 10^38.
    // So we can use i128 for exact sums.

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
                // If parsing fails, we should probably handle it gracefully.
                // The problem statement says "Read integers", implying valid input.
                // But to be safe, we skip invalid lines or exit? 
                // "Always exit with status 0". 
                // If an error occurs, maybe print ERR? 
                // The prompt mentions "including after printing an error line such as `ERR`".
                // This suggests that if something goes wrong, we might print ERR.
                // However, usually competitive programming inputs are well-formed.
                // Let's assume valid input as per spec. If parse fails, we just ignore?
                // Or better: print ERR and exit 0?
                // Let's stick to ignoring invalid lines unless specified otherwise.
                // Actually, re-reading: "Hidden tests cover every rule... Always exit with status 0, including after printing an error line such as ERR."
                // This implies if we detect an error condition (like non-integer), we should print ERR.
                // But the task says "Read integers". It doesn't explicitly say what to do on bad input.
                // Given the constraints, I'll assume all non-empty lines are valid integers.
                // If parse fails, I will treat it as an error case.
                println!("ERR");
                return;
            }
        }
    }

    println!("{}", total_sum);
    println!("{}", max_prefix_sum);
}

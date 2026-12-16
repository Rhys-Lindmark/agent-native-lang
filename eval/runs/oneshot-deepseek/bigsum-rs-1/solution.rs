use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse into arbitrary-precision integers stored as sign + magnitude in base 10^9.
    // To keep things simple and correct, we implement a small BigInt with i128 limbs.
    // Since |x| <= 10^18 and up to 10^5 numbers, sum magnitude <= 10^23, fits easily
    // in i128 range? 10^23 > i128 max (~1.7e38)? No, i128 max ~1.7e38, so 10^23 fits.
    // Actually 10^5 * 10^18 = 10^23, well within i128 (max ~1.7e38). So we can just use i128!
    // Wait: i128 max is about 1.7 * 10^38. 10^23 is fine. So plain i128 works.

    let mut total: i128 = 0;
    let mut prefix: i128 = 0;
    let mut max_prefix: i128 = 0;

    for line in input.lines() {
        let s = line.trim();
        if s.is_empty() {
            continue;
        }
        let x: i128 = s.parse().unwrap();
        total += x;
        prefix += x;
        if prefix > max_prefix {
            max_prefix = prefix;
        }
    }

    println!("{}", total);
    println!("{}", max_prefix);
}

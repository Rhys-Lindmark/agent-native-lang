use std::io::{self, Read, Write};

const LIMBS: usize = 8; // enough for 1e5 * 1e18 = 1e23

#[derive(Clone, Copy, PartialEq, Eq)]
struct BigInt {
    neg: bool,
    limbs: [u64; LIMBS],
}

impl BigInt {
    fn zero() -> Self {
        BigInt {
            neg: false,
            limbs: [0; LIMBS],
        }
    }

    fn from_i64(v: i64) -> Self {
        let mut b = BigInt::zero();
        if v < 0 {
            b.neg = true;
            b.limbs[0] = (v as i128).unsigned_abs() as u64;
        } else {
            b.limbs[0] = v as u64;
        }
        b
    }

    fn is_zero(&self) -> bool {
        self.limbs.iter().all(|&x| x == 0)
    }

    fn cmp_abs(&self, other: &Self) -> std::cmp::Ordering {
        for i in (0..LIMBS).rev() {
            if self.limbs[i] != other.limbs[i] {
                return self.limbs[i].cmp(&other.limbs[i]);
            }
        }
        std::cmp::Ordering::Equal
    }

    fn add_abs(a: &Self, b: &Self) -> Self {
        let mut r = BigInt::zero();
        let mut carry = 0u64;
        for i in 0..LIMBS {
            let (s1, c1) = a.limbs[i].overflowing_add(b.limbs[i]);
            let (s2, c2) = s1.overflowing_add(carry);
            r.limbs[i] = s2;
            carry = (c1 as u64) + (c2 as u64);
        }
        r
    }

    // assumes |a| >= |b|
    fn sub_abs(a: &Self, b: &Self) -> Self {
        let mut r = BigInt::zero();
        let mut borrow = 0u64;
        for i in 0..LIMBS {
            let (d1, b1) = a.limbs[i].overflowing_sub(b.limbs[i]);
            let (d2, b2) = d1.overflowing_sub(borrow);
            r.limbs[i] = d2;
            borrow = (b1 as u64) + (b2 as u64);
        }
        r
    }

    fn add(&self, other: &Self) -> Self {
        if self.neg == other.neg {
            let mut r = Self::add_abs(self, other);
            r.neg = self.neg;
            if r.is_zero() {
                r.neg = false;
            }
            r
        } else {
            match self.cmp_abs(other) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mut r = Self::sub_abs(self, other);
                    r.neg = self.neg;
                    if r.is_zero() {
                        r.neg = false;
                    }
                    r
                }
                std::cmp::Ordering::Less => {
                    let mut r = Self::sub_abs(other, self);
                    r.neg = other.neg;
                    if r.is_zero() {
                        r.neg = false;
                    }
                    r
                }
            }
        }
    }

    fn to_string(&self) -> String {
        if self.is_zero() {
            return "0".to_string();
        }
        let mut digits: Vec<u8> = Vec::new();
        let mut cur = *self;
        while !cur.is_zero() {
            // divide by 10^19
            let mut rem: u128 = 0;
            for i in (0..LIMBS).rev() {
                let val = (rem << 64) | (cur.limbs[i] as u128);
                cur.limbs[i] = (val / 10_000_000_000_000_000_000u128) as u64;
                rem = val % 10_000_000_000_000_000_000u128;
            }
            let mut chunk = rem as u64;
            if cur.is_zero() {
                while chunk > 0 {
                    digits.push(b'0' + (chunk % 10) as u8);
                    chunk /= 10;
                }
            } else {
                for _ in 0..19 {
                    digits.push(b'0' + (chunk % 10) as u8);
                    chunk /= 10;
                }
            }
        }
        while digits.len() > 1 && *digits.last().unwrap() == b'0' {
            digits.pop();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        for &d in digits.iter().rev() {
            s.push(d as char);
        }
        s
    }
}

fn parse_i64(s: &str) -> Option<i64> {
    s.parse::<i64>().ok()
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    let mut sum = BigInt::zero();
    let mut prefix = BigInt::zero();
    let mut max_prefix = BigInt::zero();

    for line in input.lines() {
        let t = line.trim();
        if t.is_empty() {
            continue;
        }
        match parse_i64(t) {
            Some(v) => {
                let b = BigInt::from_i64(v);
                sum = sum.add(&b);
                prefix = prefix.add(&b);
                if prefix.neg != max_prefix.neg {
                    if !prefix.neg {
                        max_prefix = prefix;
                    }
                } else if prefix.neg {
                    // both negative: max is the one closer to zero, i.e. smaller abs
                    if prefix.cmp_abs(&max_prefix) == std::cmp::Ordering::Less {
                        max_prefix = prefix;
                    }
                } else {
                    if prefix.cmp_abs(&max_prefix) == std::cmp::Ordering::Greater {
                        max_prefix = prefix;
                    }
                }
            }
            None => {
                println!("ERR");
                return;
            }
        }
    }

    let out = format!("{}\n{}\n", sum.to_string(), max_prefix.to_string());
    let stdout = io::stdout();
    let mut lock = stdout.lock();
    let _ = lock.write_all(out.as_bytes());
}

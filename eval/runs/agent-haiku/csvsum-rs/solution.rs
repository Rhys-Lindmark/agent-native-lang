use std::cmp::Ordering;
use std::collections::{BTreeMap, HashSet};
use std::io::{self, Read, Write};

const BASE: u64 = 1_000_000_000;

// Signed arbitrary-precision integer: little-endian base-1e9 limbs, no high zero limbs.
// Zero is always non-negative with an empty magnitude.
#[derive(Debug)]
struct Big {
    neg: bool,
    mag: Vec<u64>,
}

fn trim(v: &mut Vec<u64>) {
    while let Some(&0) = v.last() {
        v.pop();
    }
}

fn cmp_mag(a: &[u64], b: &[u64]) -> Ordering {
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    for i in (0..a.len()).rev() {
        if a[i] != b[i] {
            return a[i].cmp(&b[i]);
        }
    }
    Ordering::Equal
}

fn add_mag(a: &[u64], b: &[u64]) -> Vec<u64> {
    let mut r = Vec::with_capacity(a.len().max(b.len()) + 1);
    let mut carry = 0u64;
    for i in 0..a.len().max(b.len()) {
        let s = a.get(i).copied().unwrap_or(0) + b.get(i).copied().unwrap_or(0) + carry;
        r.push(s % BASE);
        carry = s / BASE;
    }
    if carry > 0 {
        r.push(carry);
    }
    trim(&mut r);
    r
}

// Requires a >= b in magnitude.
fn sub_mag(a: &[u64], b: &[u64]) -> Vec<u64> {
    let mut r = Vec::with_capacity(a.len());
    let mut borrow = 0i64;
    for i in 0..a.len() {
        let mut d = a[i] as i64 - b.get(i).copied().unwrap_or(0) as i64 - borrow;
        if d < 0 {
            d += BASE as i64;
            borrow = 1;
        } else {
            borrow = 0;
        }
        r.push(d as u64);
    }
    trim(&mut r);
    r
}

impl Big {
    fn zero() -> Big {
        Big { neg: false, mag: Vec::new() }
    }

    // digits: non-empty ASCII decimal digits only.
    fn from_dec(neg: bool, digits: &[u8]) -> Big {
        let mut mag = Vec::new();
        let mut end = digits.len();
        while end > 0 {
            let start = end.saturating_sub(9);
            let mut limb = 0u64;
            for &d in &digits[start..end] {
                limb = limb * 10 + (d - b'0') as u64;
            }
            mag.push(limb);
            end = start;
        }
        trim(&mut mag);
        let neg = neg && !mag.is_empty();
        Big { neg, mag }
    }

    fn add(&self, o: &Big) -> Big {
        if self.neg == o.neg {
            return Big { neg: self.neg, mag: add_mag(&self.mag, &o.mag) };
        }
        match cmp_mag(&self.mag, &o.mag) {
            Ordering::Equal => Big::zero(),
            Ordering::Greater => Big { neg: self.neg, mag: sub_mag(&self.mag, &o.mag) },
            Ordering::Less => Big { neg: o.neg, mag: sub_mag(&o.mag, &self.mag) },
        }
    }

    fn render(&self) -> String {
        if self.mag.is_empty() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        let n = self.mag.len();
        s.push_str(&self.mag[n - 1].to_string());
        for i in (0..n - 1).rev() {
            s.push_str(&format!("{:09}", self.mag[i]));
        }
        s
    }
}

// Parses CSV records. Returns None on any syntax error.
fn parse(data: &[u8]) -> Option<Vec<Vec<Vec<u8>>>> {
    let n = data.len();
    let mut records = Vec::new();
    let mut pos = 0usize;
    while pos < n {
        let mut rec: Vec<Vec<u8>> = Vec::new();
        loop {
            let mut field = Vec::new();
            if pos < n && data[pos] == b'"' {
                pos += 1;
                loop {
                    if pos >= n {
                        return None; // unclosed quote
                    }
                    if data[pos] == b'"' {
                        if pos + 1 < n && data[pos + 1] == b'"' {
                            field.push(b'"');
                            pos += 2;
                        } else {
                            pos += 1;
                            break;
                        }
                    } else {
                        field.push(data[pos]);
                        pos += 1;
                    }
                }
                if pos < n && data[pos] != b',' && data[pos] != b'\n' {
                    return None;
                }
            } else {
                while pos < n && data[pos] != b',' && data[pos] != b'\n' {
                    if data[pos] == b'"' {
                        return None;
                    }
                    field.push(data[pos]);
                    pos += 1;
                }
            }
            rec.push(field);
            if pos >= n {
                break;
            }
            if data[pos] == b',' {
                pos += 1;
                continue;
            }
            // newline ends the record
            pos += 1;
            break;
        }
        records.push(rec);
    }
    Some(records)
}

fn run(input: &[u8]) -> Option<Vec<u8>> {
    let (first, rest) = match input.iter().position(|&c| c == b'\n') {
        Some(p) => (&input[..p], &input[p + 1..]),
        None => (input, &input[input.len()..]),
    };

    // First line: exactly `G V`, one space, both names non-empty.
    if first.iter().filter(|&&c| c == b' ').count() != 1 {
        return None;
    }
    let sp = first.iter().position(|&c| c == b' ')?;
    let g = &first[..sp];
    let v = &first[sp + 1..];
    if g.is_empty() || v.is_empty() {
        return None;
    }

    let records: Vec<Vec<Vec<u8>>> = parse(rest)?
        .into_iter()
        .filter(|r| !(r.len() == 1 && r[0].is_empty()))
        .collect();

    let mut out = Vec::new();
    if records.is_empty() {
        return Some(out);
    }

    let header = &records[0];
    let mut seen = HashSet::new();
    for h in header {
        if !seen.insert(h.as_slice()) {
            return None;
        }
    }
    let gi = header.iter().position(|h| h.as_slice() == g)?;
    let vi = header.iter().position(|h| h.as_slice() == v)?;

    let mut sums: BTreeMap<Vec<u8>, Big> = BTreeMap::new();
    for rec in &records[1..] {
        if rec.len() != header.len() {
            return None;
        }
        let vs = &rec[vi];
        let (neg, digits) = if vs.first() == Some(&b'-') {
            (true, &vs[1..])
        } else {
            (false, &vs[..])
        };
        if digits.is_empty() || !digits.iter().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let amount = Big::from_dec(neg, digits);
        let entry = sums.entry(rec[gi].clone()).or_insert_with(Big::zero);
        *entry = entry.add(&amount);
    }

    for (key, total) in &sums {
        out.extend_from_slice(key);
        out.push(b'\t');
        out.extend_from_slice(total.render().as_bytes());
        out.push(b'\n');
    }
    Some(out)
}

fn main() {
    let mut input = Vec::new();
    if io::stdin().read_to_end(&mut input).is_err() {
        println!("ERR");
        return;
    }
    let out = run(&input).unwrap_or_else(|| b"ERR\n".to_vec());
    let stdout = io::stdout();
    let mut lock = stdout.lock();
    let _ = lock.write_all(&out);
    let _ = lock.flush();
}

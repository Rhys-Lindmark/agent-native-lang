use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Debug, Clone)]
enum Op {
    Push(String),
    Add, Sub, Mul, Div, Mod,
    Lt, Eq,
    Dup, Swap, Over, Drop, Print,
    Jmp(String), Jz(String), Call(String), Ret, Halt,
    Label(String),
}

fn is_name_start(c: char) -> bool { c.is_ascii_alphabetic() || c == '_' }
fn is_name_char(c: char) -> bool { c.is_ascii_alphanumeric() || c == '_' }

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut raw: Vec<(String, usize)> = Vec::new(); // (line content stripped, original line number ignored)
    for line in input.lines() {
        let stripped = match line.find('#') {
            Some(i) => &line[..i],
            None => line,
        };
        let s = stripped.trim();
        if s.is_empty() { continue; }
        raw.push((s.to_string(), 0));
    }

    // Parse into instructions with labels attached.
    let mut instrs: Vec<Op> = Vec::new();
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut dup_label = false;

    for (s, _) in &raw {
        // Check if label definition: name followed by ':' and nothing else
        if let Some(colon) = s.find(':') {
            let name = &s[..colon];
            let rest = s[colon+1..].trim();
            if rest.is_empty() && !name.is_empty() {
                let mut ok = is_name_start(name.chars().next().unwrap());
                for c in name.chars() {
                    if !is_name_char(c) { ok = false; break; }
                }
                if ok {
                    if labels.contains_key(name) {
                        dup_label = true;
                    } else {
                        labels.insert(name.to_string(), instrs.len());
                    }
                    continue;
                }
            }
        }
        // Instruction
        let parts: Vec<&str> = s.split_whitespace().collect();
        let op = match parts[0] {
            "push" => {
                if parts.len() != 2 { Op::Push("__BAD__".to_string()) }
                else { Op::Push(parts[1].to_string()) }
            }
            "add" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Add } }
            "sub" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Sub } }
            "mul" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Mul } }
            "div" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Div } }
            "mod" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Mod } }
            "lt" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Lt } }
            "eq" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Eq } }
            "dup" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Dup } }
            "swap" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Swap } }
            "over" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Over } }
            "drop" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Drop } }
            "print" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Print } }
            "jmp" => { if parts.len()!=2 { Op::Push("__BAD__".into()) } else { Op::Jmp(parts[1].to_string()) } }
            "jz" => { if parts.len()!=2 { Op::Push("__BAD__".into()) } else { Op::Jz(parts[1].to_string()) } }
            "call" => { if parts.len()!=2 { Op::Push("__BAD__".into()) } else { Op::Call(parts[1].to_string()) } }
            "ret" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Ret } }
            "halt" => { if parts.len()!=1 { Op::Push("__BAD__".into()) } else { Op::Halt } }
            _ => Op::Push("__BAD__".into()),
        };
        instrs.push(op);
    }

    if dup_label {
        println!("ERR duplicate label");
        return;
    }

    // Validate instructions
    let mut bad = false;
    let mut unknown = false;
    for op in &instrs {
        match op {
            Op::Push(s) => {
                if s == "__BAD__" || s.parse::<BigInt>().is_err() {
                    bad = true;
                }
            }
            Op::Jmp(l) | Op::Jz(l) | Op::Call(l) => {
                if !labels.contains_key(l) {
                    unknown = true;
                }
            }
            _ => {}
        }
    }
    if bad {
        println!("ERR bad instruction");
        return;
    }
    if unknown {
        println!("ERR unknown label");
        return;
    }

    // Execute
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;
    let stdout = io::stdout();
    let mut out = stdout.lock();

    loop {
        if pc >= instrs.len() { break; }
        steps += 1;
        if steps > 100000 {
            let _ = writeln!(out, "ERR step limit");
            return;
        }
        let op = instrs[pc].clone();
        pc += 1;
        match op {
            Op::Push(s) => {
                stack.push(s.parse::<BigInt>().unwrap());
            }
            Op::Add | Op::Sub | Op::Mul | Op::Div | Op::Mod | Op::Lt | Op::Eq => {
                if stack.len() < 2 {
                    let _ = writeln!(out, "ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let r = match op {
                    Op::Add => a.add(&b),
                    Op::Sub => a.sub(&b),
                    Op::Mul => a.mul(&b),
                    Op::Div => {
                        if b.is_zero() {
                            let _ = writeln!(out, "ERR division by zero");
                            return;
                        }
                        a.div(&b)
                    }
                    Op::Mod => {
                        if b.is_zero() {
                            let _ = writeln!(out, "ERR division by zero");
                            return;
                        }
                        a.rem(&b)
                    }
                    Op::Lt => BigInt::from_i64(if a.lt(&b) {1} else {0}),
                    Op::Eq => BigInt::from_i64(if a.eq(&b) {1} else {0}),
                    _ => unreachable!(),
                };
                stack.push(r);
            }
            Op::Dup => {
                if stack.is_empty() { let _ = writeln!(out, "ERR stack underflow"); return; }
                let v = stack.last().unwrap().clone();
                stack.push(v);
            }
            Op::Swap => {
                if stack.len() < 2 { let _ = writeln!(out, "ERR stack underflow"); return; }
                let n = stack.len();
                stack.swap(n-1, n-2);
            }
            Op::Over => {
                if stack.len() < 2 { let _ = writeln!(out, "ERR stack underflow"); return; }
                let n = stack.len();
                let v = stack[n-2].clone();
                stack.push(v);
            }
            Op::Drop => {
                if stack.is_empty() { let _ = writeln!(out, "ERR stack underflow"); return; }
                stack.pop();
            }
            Op::Print => {
                if stack.is_empty() { let _ = writeln!(out, "ERR stack underflow"); return; }
                let v = stack.pop().unwrap();
                let _ = writeln!(out, "{}", v.to_string());
            }
            Op::Jmp(l) => {
                pc = labels[&l];
            }
            Op::Jz(l) => {
                if stack.is_empty() { let _ = writeln!(out, "ERR stack underflow"); return; }
                let v = stack.pop().unwrap();
                if v.is_zero() { pc = labels[&l]; }
            }
            Op::Call(l) => {
                if call_stack.len() >= 1000 {
                    let _ = writeln!(out, "ERR call depth");
                    return;
                }
                call_stack.push(pc);
                pc = labels[&l];
            }
            Op::Ret => {
                match call_stack.pop() {
                    Some(p) => pc = p,
                    None => { let _ = writeln!(out, "ERR return without call"); return; }
                }
            }
            Op::Halt => break,
            Op::Label(_) => {}
        }
    }
    let _ = out.flush();
}

// ---- BigInt implementation (minimal, arbitrary precision) ----

#[derive(Clone, Debug)]
struct BigInt {
    neg: bool,
    digits: Vec<u32>, // little-endian base 1e9
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self { BigInt { neg: false, digits: vec![] } }
    fn from_i64(v: i64) -> Self {
        if v == 0 { return BigInt::zero(); }
        let neg = v < 0;
        let mut uv = if v < 0 { (v as i128).unsigned_abs() as u64 } else { v as u64 };
        let mut digits = Vec::new();
        while uv > 0 {
            digits.push((uv % BASE) as u32);
            uv /= BASE;
        }
        BigInt { neg, digits }
    }
    fn is_zero(&self) -> bool { self.digits.is_empty() }
    fn normalize(&mut self) {
        while let Some(&0) = self.digits.last() { self.digits.pop(); }
        if self.digits.is_empty() { self.neg = false; }
    }
    fn to_string(&self) -> String {
        if self.digits.is_empty() { return "0".to_string(); }
        let mut s = String::new();
        if self.neg { s.push('-'); }
        s.push_str(&self.digits.last().unwrap().to_string());
        for i in (0..self.digits.len()-1).rev() {
            s.push_str(&format!("{:09}", self.digits[i]));
        }
        s
    }
    fn parse(s: &str) -> Result<BigInt, ()> {
        let s = s.trim();
        if s.is_empty() { return Err(()); }
        let (neg, rest) = if let Some(r) = s.strip_prefix('-') { (true, r) } else { (false, s) };
        if rest.is_empty() { return Err(()); }
        if !rest.chars().all(|c| c.is_ascii_digit()) { return Err(()); }
        // strip leading zeros
        let rest = rest.trim_start_matches('0');
        if rest.is_empty() { return Ok(BigInt::zero()); }
        let bytes = rest.as_bytes();
        let mut digits = Vec::new();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let chunk = std::str::from_utf8(&bytes[start..i]).unwrap();
            digits.push(chunk.parse::<u32>().unwrap());
            i = start;
        }
        let mut r = BigInt { neg, digits };
        r.normalize();
        Ok(r)
    }
    fn cmp_abs(&self, o: &BigInt) -> std::cmp::Ordering {
        use std::cmp::Ordering::*;
        if self.digits.len() != o.digits.len() {
            return self.digits.len().cmp(&o.digits.len());
        }
        for i in (0..self.digits.len()).rev() {
            match self.digits[i].cmp(&o.digits[i]) {
                Equal => continue,
                x => return x,
            }
        }
        Equal
    }
    fn add_abs(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut r = Vec::with_capacity(a.len().max(b.len()) + 1);
        let mut carry = 0u64;
        for i in 0..a.len().max(b.len()) {
            let av = if i < a.len() { a[i] as u64 } else { 0 };
            let bv = if i < b.len() { b[i] as u64 } else { 0 };
            let s = av + bv + carry;
            r.push((s % BASE) as u32);
            carry = s / BASE;
        }
        if carry > 0 { r.push(carry as u32); }
        r
    }
    fn sub_abs(a: &[u32], b: &[u32]) -> Vec<u32> {
        // requires a >= b
        let mut r = Vec::with_capacity(a.len());
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let av = a[i] as i64;
            let bv = if i < b.len() { b[i] as i64 } else { 0 };
            let mut d = av - bv - borrow;
            if d < 0 { d += BASE as i64; borrow = 1; } else { borrow = 0; }
            r.push(d as u32);
        }
        r
    }
    fn add(&self, o: &BigInt) -> BigInt {
        if self.neg == o.neg {
            let mut r = BigInt { neg: self.neg, digits: Self::add_abs(&self.digits, &o.digits) };
            r.normalize();
            r
        } else {
            match self.cmp_abs(o) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let mut r = BigInt { neg: self.neg, digits: Self::sub_abs(&self.digits, &o.digits) };
                    r.normalize();
                    r
                }
                std::cmp::Ordering::Less => {
                    let mut r = BigInt { neg: o.neg, digits: Self::sub_abs(&o.digits, &self.digits) };
                    r.normalize();
                    r
                }
            }
        }
    }
    fn sub(&self, o: &BigInt) -> BigInt {
        let neg_o = BigInt { neg: !o.neg, digits: o.digits.clone() };
        self.add(&neg_o)
    }
    fn mul(&self, o: &BigInt) -> BigInt {
        if self.is_zero() || o.is_zero() { return BigInt::zero(); }
        let mut r = vec![0u64; self.digits.len() + o.digits.len()];
        for i in 0..self.digits.len() {
            let mut carry = 0u64;
            for j in 0..o.digits.len() {
                let cur = r[i+j] + (self.digits[i] as u64) * (o.digits[j] as u64) + carry;
                r[i+j] = cur % BASE;
                carry = cur / BASE;
            }
            let mut k = i + o.digits.len();
            while carry > 0 {
                let cur = r[k] + carry;
                r[k] = cur % BASE;
                carry = cur / BASE;
                k += 1;
            }
        }
        let mut digits: Vec<u32> = r.into_iter().map(|x| x as u32).collect();
        while let Some(&0) = digits.last() { digits.pop(); }
        let mut res = BigInt { neg: self.neg != o.neg, digits };
        res.normalize();
        res
    }
    // Long division, returns (quotient, remainder) with remainder sign of dividend.
    fn divmod(&self, o: &BigInt) -> (BigInt, BigInt) {
        // o is non-zero (checked by caller)
        if self.cmp_abs(o) == std::cmp::Ordering::Less {
            let q = BigInt::zero();
            let r = self.clone();
            return (q, r);
        }
        // Binary long division by digit.
        // We'll implement schoolbook division using base 1e9.
        let mut quotient: Vec<u32> = vec![0; self.digits.len()];
        let mut remainder = BigInt::zero();
        for i in (0..self.digits.len()).rev() {
            // remainder = remainder * BASE + self.digits[i]
            remainder.digits.insert(0, self.digits[i]);
            remainder.neg = false;
            // find how many times o fits in remainder (0..=BASE-1)
            // binary search
            let mut lo: u64 = 0;
            let mut hi: u64 = BASE - 1;
            let mut best: u64 = 0;
            while lo <= hi {
                let mid = (lo + hi) / 2;
                let mut cand = o.mul_small(mid);
                cand.neg = false;
                if cand.cmp_abs(&remainder) != std::cmp::Ordering::Greater {
                    best = mid;
                    if mid == BASE - 1 { break; }
                    lo = mid + 1;
                } else {
                    if mid == 0 { break; }
                    hi = mid - 1;
                }
            }
            quotient[i] = best as u32;
            let sub = o.mul_small(best);
            remainder = remainder.sub_abs_into(&sub);
        }
        let mut q = BigInt { neg: self.neg != o.neg, digits: quotient };
        q.normalize();
        let mut r = remainder;
        r.neg = self.neg && !r.is_zero();
        r.normalize();
        (q, r)
    }
    fn mul_small(&self, m: u64) -> BigInt {
        if m == 0 || self.is_zero() { return BigInt::zero(); }
        let mut r = Vec::with_capacity(self.digits.len() + 1);
        let mut carry = 0u64;
        for &d in &self.digits {
            let cur = (d as u64) * m + carry;
            r.push((cur % BASE) as u32);
            carry = cur / BASE;
        }
        while carry > 0 {
            r.push((carry % BASE) as u32);
            carry /= BASE;
        }
        let mut res = BigInt { neg: self.neg, digits: r };
        res.normalize();
        res
    }
    fn sub_abs_into(&self, o: &BigInt) -> BigInt {
        // self >= o, both non-negative
        let mut r = BigInt { neg: false, digits: Self::sub_abs(&self.digits, &o.digits) };
        r.normalize();
        r
    }
    fn div(&self, o: &BigInt) -> BigInt {
        self.divmod(o).0
    }
    fn rem(&self, o: &BigInt) -> BigInt {
        self.divmod(o).1
    }
    fn lt(&self, o: &BigInt) -> bool {
        match (self.neg, o.neg) {
            (false, true) => false,
            (true, false) => true,
            (false, false) => self.cmp_abs(o) == std::cmp::Ordering::Less,
            (true, true) => self.cmp_abs(o) == std::cmp::Ordering::Greater,
        }
    }
    fn eq(&self, o: &BigInt) -> bool {
        self.neg == o.neg && self.digits == o.digits
    }
}

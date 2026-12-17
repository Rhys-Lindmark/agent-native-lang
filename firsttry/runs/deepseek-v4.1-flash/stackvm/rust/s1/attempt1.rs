use std::io::{self, Read, Write};

#[derive(Clone, Debug)]
enum Instr {
    Push(String),
    Add,
    Sub,
    Mul,
    Div,
    Mod,
    Lt,
    Eq,
    Dup,
    Swap,
    Over,
    Drop,
    Print,
    Jmp(String),
    Jz(String),
    Call(String),
    Ret,
    Halt,
}

fn is_ident_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}
fn is_ident_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}
fn valid_label(s: &str) -> bool {
    let mut chars = s.chars();
    match chars.next() {
        Some(c) if is_ident_start(c) => {}
        _ => return false,
    }
    chars.all(is_ident_char)
}

// Big integer as sign + magnitude decimal string, minimal representation.
#[derive(Clone, Debug)]
struct BigInt {
    neg: bool,
    mag: String, // no leading zeros, "0" for zero
}

impl BigInt {
    fn zero() -> BigInt {
        BigInt { neg: false, mag: "0".to_string() }
    }
    fn from_str(s: &str) -> Option<BigInt> {
        let (neg, digits) = if let Some(rest) = s.strip_prefix('-') {
            (true, rest)
        } else {
            (false, s)
        };
        if digits.is_empty() || !digits.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }
        let trimmed = digits.trim_start_matches('0');
        if trimmed.is_empty() {
            Some(BigInt::zero())
        } else {
            Some(BigInt { neg, mag: trimmed.to_string() })
        }
    }
    fn is_zero(&self) -> bool {
        self.mag == "0"
    }
    fn cmp_mag(a: &str, b: &str) -> std::cmp::Ordering {
        use std::cmp::Ordering::*;
        if a.len() != b.len() {
            return a.len().cmp(&b.len());
        }
        a.cmp(b)
    }
    fn add_mag(a: &str, b: &str) -> String {
        let mut res = Vec::new();
        let (mut i, mut j) = (a.len(), b.len());
        let mut carry = 0u8;
        let ab = a.as_bytes();
        let bb = b.as_bytes();
        while i > 0 || j > 0 || carry > 0 {
            let da = if i > 0 { i -= 1; ab[i] - b'0' } else { 0 };
            let db = if j > 0 { j -= 1; bb[j] - b'0' } else { 0 };
            let s = da + db + carry;
            res.push(b'0' + (s % 10));
            carry = s / 10;
        }
        res.reverse();
        String::from_utf8(res).unwrap()
    }
    // a >= b required
    fn sub_mag(a: &str, b: &str) -> String {
        let mut res = Vec::new();
        let (mut i, mut j) = (a.len(), b.len());
        let mut borrow = 0i32;
        let ab = a.as_bytes();
        let bb = b.as_bytes();
        while i > 0 {
            i -= 1;
            let mut da = (ab[i] - b'0') as i32 - borrow;
            let db = if j > 0 { j -= 1; (bb[j] - b'0') as i32 } else { 0 };
            if da < db {
                da += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            res.push(b'0' + (da - db) as u8);
        }
        while res.len() > 1 && *res.last().unwrap() == b'0' {
            res.pop();
        }
        res.reverse();
        String::from_utf8(res).unwrap()
    }
    fn mul_mag(a: &str, b: &str) -> String {
        if a == "0" || b == "0" {
            return "0".to_string();
        }
        let ab = a.as_bytes();
        let bb = b.as_bytes();
        let mut res = vec![0u32; a.len() + b.len()];
        for i in (0..a.len()).rev() {
            for j in (0..b.len()).rev() {
                let da = (ab[i] - b'0') as u32;
                let db = (bb[j] - b'0') as u32;
                let prod = da * db + res[i + j + 1];
                res[i + j + 1] = prod % 10;
                res[i + j] += prod / 10;
            }
        }
        let mut s = String::new();
        let mut started = false;
        for &d in &res {
            if d != 0 {
                started = true;
            }
            if started {
                s.push((b'0' + d as u8) as char);
            }
        }
        if s.is_empty() {
            "0".to_string()
        } else {
            s
        }
    }
    // long division of magnitudes: returns (quotient, remainder)
    fn divmod_mag(a: &str, b: &str) -> (String, String) {
        // b != "0"
        if Self::cmp_mag(a, b) == std::cmp::Ordering::Less {
            return ("0".to_string(), a.to_string());
        }
        let ab = a.as_bytes();
        let mut quotient = String::new();
        let mut rem = String::new();
        for &d in ab {
            if rem == "0" {
                rem.clear();
            }
            rem.push(d as char);
            let trimmed = rem.trim_start_matches('0');
            rem = if trimmed.is_empty() { "0".to_string() } else { trimmed.to_string() };
            let mut q = 0u8;
            while Self::cmp_mag(&rem, b) != std::cmp::Ordering::Less {
                rem = Self::sub_mag(&rem, b);
                q += 1;
            }
            quotient.push((b'0' + q) as char);
        }
        let qt = quotient.trim_start_matches('0');
        let q = if qt.is_empty() { "0".to_string() } else { qt.to_string() };
        (q, rem)
    }
    fn negate(&self) -> BigInt {
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { neg: !self.neg, mag: self.mag.clone() }
        }
    }
    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            BigInt { neg: self.neg, mag: Self::add_mag(&self.mag, &other.mag) }
        } else {
            match Self::cmp_mag(&self.mag, &other.mag) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    BigInt { neg: self.neg, mag: Self::sub_mag(&self.mag, &other.mag) }
                }
                std::cmp::Ordering::Less => {
                    BigInt { neg: other.neg, mag: Self::sub_mag(&other.mag, &self.mag) }
                }
            }
        }
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.negate())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        let mag = Self::mul_mag(&self.mag, &other.mag);
        if mag == "0" {
            BigInt::zero()
        } else {
            BigInt { neg: self.neg != other.neg, mag }
        }
    }
    // truncated toward zero; returns (quotient, remainder with sign of a)
    fn divmod(&self, other: &BigInt) -> (BigInt, BigInt) {
        let (q, r) = Self::divmod_mag(&self.mag, &other.mag);
        let qneg = if q == "0" { false } else { self.neg != other.neg };
        let rneg = if r == "0" { false } else { self.neg };
        (
            BigInt { neg: qneg, mag: q },
            BigInt { neg: rneg, mag: r },
        )
    }
    fn cmp(&self, other: &BigInt) -> std::cmp::Ordering {
        use std::cmp::Ordering::*;
        if self.neg != other.neg {
            if self.neg { return Less; } else { return Greater; }
        }
        let ord = Self::cmp_mag(&self.mag, &other.mag);
        if self.neg { ord.reverse() } else { ord }
    }
    fn eq(&self, other: &BigInt) -> bool {
        self.neg == other.neg && self.mag == other.mag
    }
    fn to_string(&self) -> String {
        if self.neg && self.mag != "0" {
            format!("-{}", self.mag)
        } else {
            self.mag.clone()
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).ok();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    // Parse lines
    let mut instrs: Vec<Instr> = Vec::new();
    let mut labels: Vec<(String, usize)> = Vec::new();
    let mut label_dup = false;

    for raw_line in input.lines() {
        let line = match raw_line.find('#') {
            Some(idx) => &raw_line[..idx],
            None => raw_line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        // label?
        if let Some(name) = line.strip_suffix(':') {
            let name = name.trim();
            // must be a single token and valid label
            if !name.is_empty() && !name.contains(char::is_whitespace) && valid_label(name) {
                if labels.iter().any(|(n, _)| n == name) {
                    label_dup = true;
                } else {
                    labels.push((name.to_string(), instrs.len()));
                }
                continue;
            }
            // otherwise fall through: it's a bad instruction (will be caught)
        }
        // instruction: split by whitespace
        let parts: Vec<&str> = line.split_whitespace().collect();
        let opcode = parts[0];
        let instr = match opcode {
            "push" => {
                if parts.len() != 2 {
                    Instr::Push("\u{0}bad".to_string()) // marker for bad
                } else {
                    Instr::Push(parts[1].to_string())
                }
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap"
            | "over" | "drop" | "print" | "ret" | "halt" => {
                if parts.len() != 1 {
                    Instr::Push("\u{0}bad".to_string())
                } else {
                    match opcode {
                        "add" => Instr::Add,
                        "sub" => Instr::Sub,
                        "mul" => Instr::Mul,
                        "div" => Instr::Div,
                        "mod" => Instr::Mod,
                        "lt" => Instr::Lt,
                        "eq" => Instr::Eq,
                        "dup" => Instr::Dup,
                        "swap" => Instr::Swap,
                        "over" => Instr::Over,
                        "drop" => Instr::Drop,
                        "print" => Instr::Print,
                        "ret" => Instr::Ret,
                        "halt" => Instr::Halt,
                        _ => unreachable!(),
                    }
                }
            }
            "jmp" | "jz" | "call" => {
                if parts.len() != 2 {
                    Instr::Push("\u{0}bad".to_string())
                } else {
                    let l = parts[1].to_string();
                    match opcode {
                        "jmp" => Instr::Jmp(l),
                        "jz" => Instr::Jz(l),
                        "call" => Instr::Call(l),
                        _ => unreachable!(),
                    }
                }
            }
            _ => Instr::Push("\u{0}bad".to_string()),
        };
        instrs.push(instr);
    }

    // Validation order: duplicate label first
    if label_dup {
        writeln!(out, "ERR duplicate label").ok();
        return;
    }
    // Then bad instruction / unknown label, scanning in order
    let find_label = |name: &str| -> Option<usize> {
        labels.iter().find(|(n, _)| n == name).map(|(_, p)| *p)
    };
    for instr in &instrs {
        match instr {
            Instr::Push(s) => {
                if s == "\u{0}bad" || BigInt::from_str(s).is_none() {
                    writeln!(out, "ERR bad instruction").ok();
                    return;
                }
            }
            Instr::Jmp(l) | Instr::Jz(l) | Instr::Call(l) => {
                if find_label(l).is_none() {
                    writeln!(out, "ERR unknown label").ok();
                    return;
                }
            }
            _ => {}
        }
    }

    // Execute
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;

    loop {
        if pc >= instrs.len() {
            break;
        }
        if steps >= 100000 {
            writeln!(out, "ERR step limit").ok();
            return;
        }
        steps += 1;

        let instr = instrs[pc].clone();
        let mut next_pc = pc + 1;
        match instr {
            Instr::Push(s) => {
                stack.push(BigInt::from_str(&s).unwrap());
            }
            Instr::Add | Instr::Sub | Instr::Mul | Instr::Div | Instr::Mod | Instr::Lt
            | Instr::Eq => {
                if stack.len() < 2 {
                    flush_out(&mut out, &[]);
                    // we already wrote prints directly; just print error
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                match instr {
                    Instr::Add => stack.push(a.add(&b)),
                    Instr::Sub => stack.push(a.sub(&b)),
                    Instr::Mul => stack.push(a.mul(&b)),
                    Instr::Div => {
                        if b.is_zero() {
                            writeln!(out, "ERR division by zero").ok();
                            return;
                        }
                        let (q, _) = a.divmod(&b);
                        stack.push(q);
                    }
                    Instr::Mod => {
                        if b.is_zero() {
                            writeln!(out, "ERR division by zero").ok();
                            return;
                        }
                        let (_, r) = a.divmod(&b);
                        stack.push(r);
                    }
                    Instr::Lt => {
                        let v = if a.cmp(&b) == std::cmp::Ordering::Less {
                            BigInt::from_str("1").unwrap()
                        } else {
                            BigInt::zero()
                        };
                        stack.push(v);
                    }
                    Instr::Eq => {
                        let v = if a.eq(&b) {
                            BigInt::from_str("1").unwrap()
                        } else {
                            BigInt::zero()
                        };
                        stack.push(v);
                    }
                    _ => unreachable!(),
                }
            }
            Instr::Dup => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let t = stack.last().unwrap().clone();
                stack.push(t);
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let n = stack.len();
                stack.swap(n - 1, n - 2);
            }
            Instr::Over => {
                if stack.len() < 2 {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let n = stack.len();
                let v = stack[n - 2].clone();
                stack.push(v);
            }
            Instr::Drop => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                stack.pop();
            }
            Instr::Print => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let v = stack.pop().unwrap();
                writeln!(out, "{}", v.to_string()).ok();
            }
            Instr::Jmp(l) => {
                next_pc = find_label(&l).unwrap();
            }
            Instr::Jz(l) => {
                if stack.is_empty() {
                    writeln!(out, "ERR stack underflow").ok();
                    return;
                }
                let v = stack.pop().unwrap();
                if v.is_zero() {
                    next_pc = find_label(&l).unwrap();
                }
            }
            Instr::Call(l) => {
                if call_stack.len() >= 1000 {
                    writeln!(out, "ERR call depth").ok();
                    return;
                }
                call_stack.push(pc + 1);
                next_pc = find_label(&l).unwrap();
            }
            Instr::Ret => {
                if call_stack.is_empty() {
                    writeln!(out, "ERR return without call").ok();
                    return;
                }
                next_pc = call_stack.pop().unwrap();
            }
            Instr::Halt => {
                break;
            }
        }
        pc = next_pc;
    }
}

fn flush_out<W: Write>(_out: &mut W, _: &[u8]) {
    // Prints are written directly to the locked stdout; nothing buffered here.
}

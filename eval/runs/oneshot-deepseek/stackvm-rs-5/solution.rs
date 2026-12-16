use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Clone, Debug)]
enum Op {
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

#[derive(Clone, Debug)]
struct Instr {
    op: Op,
}

fn parse_int(s: &str) -> Option<i128> {
    // We'll use i128 for parsing but actually need unbounded... but task says unbounded.
    // Rust std only, no crates. Implement big integer.
    // Actually we need unbounded integers. Let's implement a simple BigInt.
    let _ = s;
    None
}

// Simple BigInt implementation
#[derive(Clone, Debug, PartialEq, Eq)]
struct BigInt {
    neg: bool,
    digits: Vec<u8>, // little-endian, base 10, no leading zeros except zero itself
}

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, digits: vec![0] }
    }
    fn from_str(s: &str) -> Option<Self> {
        let s = s.trim();
        if s.is_empty() { return None; }
        let (neg, rest) = if let Some(r) = s.strip_prefix('-') {
            (true, r)
        } else if let Some(r) = s.strip_prefix('+') {
            (false, r)
        } else {
            (false, s)
        };
        if rest.is_empty() { return None; }
        let mut digits = Vec::with_capacity(rest.len());
        for c in rest.chars() {
            if !c.is_ascii_digit() { return None; }
            digits.push(c as u8 - b'0');
        }
        // reverse to little-endian
        digits.reverse();
        // strip leading zeros (now at end)
        while digits.len() > 1 && *digits.last().unwrap() == 0 {
            digits.pop();
        }
        let neg = neg && !(digits.len() == 1 && digits[0] == 0);
        Some(BigInt { neg, digits })
    }
    fn is_zero(&self) -> bool {
        self.digits.len() == 1 && self.digits[0] == 0
    }
    fn cmp_abs(&self, other: &Self) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        if self.digits.len() != other.digits.len() {
            return self.digits.len().cmp(&other.digits.len());
        }
        for i in (0..self.digits.len()).rev() {
            if self.digits[i] != other.digits[i] {
                return self.digits[i].cmp(&other.digits[i]);
            }
        }
        Ordering::Equal
    }
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        use std::cmp::Ordering;
        if self.is_zero() && other.is_zero() { return Ordering::Equal; }
        if self.neg != other.neg {
            return if self.neg { Ordering::Less } else { Ordering::Greater };
        }
        let c = self.cmp_abs(other);
        if self.neg { c.reverse() } else { c }
    }
    fn add_abs(a: &Self, b: &Self) -> Self {
        let mut res = Vec::new();
        let mut carry = 0u8;
        let n = a.digits.len().max(b.digits.len());
        for i in 0..n {
            let da = *a.digits.get(i).unwrap_or(&0);
            let db = *b.digits.get(i).unwrap_or(&0);
            let s = da + db + carry;
            res.push(s % 10);
            carry = s / 10;
        }
        if carry > 0 { res.push(carry); }
        BigInt { neg: false, digits: res }
    }
    fn sub_abs(a: &Self, b: &Self) -> Self {
        // assumes |a| >= |b|
        let mut res = Vec::new();
        let mut borrow = 0i8;
        for i in 0..a.digits.len() {
            let da = a.digits[i] as i8;
            let db = *b.digits.get(i).unwrap_or(&0) as i8;
            let mut d = da - db - borrow;
            if d < 0 { d += 10; borrow = 1; } else { borrow = 0; }
            res.push(d as u8);
        }
        while res.len() > 1 && *res.last().unwrap() == 0 { res.pop(); }
        BigInt { neg: false, digits: res }
    }
    fn add(&self, other: &Self) -> Self {
        if self.neg == other.neg {
            let mut r = Self::add_abs(self, other);
            r.neg = self.neg && !r.is_zero();
            r
        } else {
            match self.cmp_abs(other) {
                std::cmp::Ordering::Equal => Self::zero(),
                std::cmp::Ordering::Greater => {
                    let mut r = Self::sub_abs(self, other);
                    r.neg = self.neg && !r.is_zero();
                    r
                }
                std::cmp::Ordering::Less => {
                    let mut r = Self::sub_abs(other, self);
                    r.neg = other.neg && !r.is_zero();
                    r
                }
            }
        }
    }
    fn neg(&self) -> Self {
        if self.is_zero() { return Self::zero(); }
        BigInt { neg: !self.neg, digits: self.digits.clone() }
    }
    fn sub(&self, other: &Self) -> Self {
        self.add(&other.neg())
    }
    fn mul(&self, other: &Self) -> Self {
        if self.is_zero() || other.is_zero() { return Self::zero(); }
        let mut res = vec![0u8; self.digits.len() + other.digits.len()];
        for i in 0..self.digits.len() {
            let mut carry = 0u32;
            for j in 0..other.digits.len() {
                let cur = res[i+j] as u32 + self.digits[i] as u32 * other.digits[j] as u32 + carry;
                res[i+j] = (cur % 10) as u8;
                carry = cur / 10;
            }
            let mut k = i + other.digits.len();
            while carry > 0 {
                let cur = res[k] as u32 + carry;
                res[k] = (cur % 10) as u8;
                carry = cur / 10;
                k += 1;
            }
        }
        while res.len() > 1 && *res.last().unwrap() == 0 { res.pop(); }
        let neg = self.neg != other.neg && !(res.len()==1 && res[0]==0);
        BigInt { neg, digits: res }
    }
    // divide abs, returns (quotient, remainder)
    fn divmod_abs(a: &Self, b: &Self) -> (Self, Self) {
        // b nonzero
        if a.cmp_abs(b) == std::cmp::Ordering::Less {
            return (Self::zero(), a.clone());
        }
        let mut quotient = vec![0u8; a.digits.len()];
        let mut rem = Self::zero();
        for i in (0..a.digits.len()).rev() {
            // rem = rem * 10 + a.digits[i]
            let mut new_digits = vec![0u8];
            new_digits.extend_from_slice(&rem.digits);
            // actually rem*10: shift
            let mut shifted = vec![0u8];
            shifted.extend_from_slice(&rem.digits);
            // wait, multiply by 10 means shift digits up (append 0 at bottom)
            // little-endian: multiply by 10 -> new digits: [0] + rem.digits
            let mut mult = vec![0u8];
            mult.extend_from_slice(&rem.digits);
            // hmm, that's wrong. Let's just do: rem*10 + digit
            // rem*10 = digits shifted: [0, rem.digits...]
            let mut m10 = vec![0u8];
            m10.extend_from_slice(&rem.digits);
            // add a.digits[i]
            let mut carry = a.digits[i];
            for d in m10.iter_mut() {
                let s = *d + carry;
                *d = s % 10;
                carry = s / 10;
            }
            while carry > 0 {
                m10.push(carry % 10);
                carry /= 10;
            }
            while m10.len() > 1 && *m10.last().unwrap() == 0 { m10.pop(); }
            rem = BigInt { neg: false, digits: m10 };
            // find largest q in 0..9 such that b*q <= rem
            let mut q = 0u8;
            for cand in (0..=9u8).rev() {
                let prod = b.mul(&BigInt { neg: false, digits: vec![cand] });
                if prod.cmp_abs(&rem) != std::cmp::Ordering::Greater {
                    q = cand;
                    break;
                }
            }
            let prod = b.mul(&BigInt { neg: false, digits: vec![q] });
            rem = Self::sub_abs(&rem, &prod);
            quotient[i] = q;
        }
        while quotient.len() > 1 && *quotient.last().unwrap() == 0 { quotient.pop(); }
        (BigInt { neg: false, digits: quotient }, rem)
    }
    fn divmod(&self, other: &Self) -> (Self, Self) {
        // truncated toward zero
        let (q_abs, r_abs) = Self::divmod_abs(self, other);
        let q_neg = self.neg != other.neg && !q_abs.is_zero();
        let r_neg = self.neg && !r_abs.is_zero();
        (BigInt { neg: q_neg, digits: q_abs.digits }, BigInt { neg: r_neg, digits: r_abs.digits })
    }
    fn to_string(&self) -> String {
        if self.is_zero() { return "0".to_string(); }
        let mut s = String::new();
        if self.neg { s.push('-'); }
        for d in self.digits.iter().rev() {
            s.push((b'0' + d) as char);
        }
        s
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    // Parse lines
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut instrs: Vec<Op> = Vec::new();
    let mut label_defs: Vec<(String, usize)> = Vec::new(); // for duplicate detection

    let mut parse_error: Option<&str> = None;

    for raw_line in input.lines() {
        let line = if let Some(idx) = raw_line.find('#') {
            &raw_line[..idx]
        } else {
            raw_line
        };
        let line = line.trim();
        if line.is_empty() { continue; }

        // Check if label definition
        if let Some(stripped) = line.strip_suffix(':') {
            let name = stripped.trim();
            if is_valid_label(name) {
                label_defs.push((name.to_string(), instrs.len()));
                continue;
            }
            // else fall through to instruction parsing? It would be bad instruction.
        }

        // Parse instruction
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() { continue; }
        let opcode = parts[0];
        let args = &parts[1..];
        let op = match opcode {
            "push" => {
                if args.len() != 1 { parse_error = Some("ERR bad instruction"); break; }
                if BigInt::from_str(args[0]).is_none() {
                    parse_error = Some("ERR bad instruction"); break;
                }
                Op::Push(args[0].to_string())
            }
            "add" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Add }
            "sub" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Sub }
            "mul" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Mul }
            "div" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Div }
            "mod" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Mod }
            "lt" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Lt }
            "eq" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Eq }
            "dup" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Dup }
            "swap" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Swap }
            "over" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Over }
            "drop" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Drop }
            "print" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Print }
            "jmp" => {
                if args.len() != 1 { parse_error = Some("ERR bad instruction"); break; }
                Op::Jmp(args[0].to_string())
            }
            "jz" => {
                if args.len() != 1 { parse_error = Some("ERR bad instruction"); break; }
                Op::Jz(args[0].to_string())
            }
            "call" => {
                if args.len() != 1 { parse_error = Some("ERR bad instruction"); break; }
                Op::Call(args[0].to_string())
            }
            "ret" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Ret }
            "halt" => { if !args.is_empty() { parse_error = Some("ERR bad instruction"); break; } Op::Halt }
            _ => { parse_error = Some("ERR bad instruction"); break; }
        };
        instrs.push(op);
    }

    if let Some(e) = parse_error {
        writeln!(out, "{}", e).unwrap();
        return;
    }

    // Check duplicate labels
    {
        let mut seen: HashMap<&str, ()> = HashMap::new();
        let mut dup = false;
        for (name, _) in &label_defs {
            if seen.contains_key(name.as_str()) { dup = true; break; }
            seen.insert(name.as_str(), ());
        }
        if dup {
            writeln!(out, "ERR duplicate label").unwrap();
            return;
        }
    }

    for (name, pos) in &label_defs {
        labels.insert(name.clone(), *pos);
    }

    // Check unknown labels
    for op in &instrs {
        let target = match op {
            Op::Jmp(l) | Op::Jz(l) | Op::Call(l) => Some(l),
            _ => None,
        };
        if let Some(l) = target {
            if !labels.contains_key(l) {
                writeln!(out, "ERR unknown label").unwrap();
                return;
            }
        }
    }

    // Execute
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;

    loop {
        if pc >= instrs.len() { break; }
        steps += 1;
        if steps > 100000 {
            writeln!(out, "ERR step limit").unwrap();
            break;
        }
        let op = &instrs[pc];
        match op {
            Op::Push(s) => {
                stack.push(BigInt::from_str(s).unwrap());
                pc += 1;
            }
            Op::Add => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.add(&b));
                pc += 1;
            }
            Op::Sub => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.sub(&b));
                pc += 1;
            }
            Op::Mul => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.mul(&b));
                pc += 1;
            }
            Op::Div => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b.is_zero() { writeln!(out, "ERR division by zero").unwrap(); break; }
                let (q, _) = a.divmod(&b);
                stack.push(q);
                pc += 1;
            }
            Op::Mod => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b.is_zero() { writeln!(out, "ERR division by zero").unwrap(); break; }
                let (_, r) = a.divmod(&b);
                stack.push(r);
                pc += 1;
            }
            Op::Lt => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let v = if a.cmp(&b) == std::cmp::Ordering::Less { 1 } else { 0 };
                stack.push(BigInt { neg: false, digits: vec![v] });
                pc += 1;
            }
            Op::Eq => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let v = if a == b { 1 } else { 0 };
                stack.push(BigInt { neg: false, digits: vec![v] });
                pc += 1;
            }
            Op::Dup => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let a = stack.last().unwrap().clone();
                stack.push(a);
                pc += 1;
            }
            Op::Swap => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let n = stack.len();
                stack.swap(n-1, n-2);
                pc += 1;
            }
            Op::Over => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let n = stack.len();
                let a = stack[n-2].clone();
                stack.push(a);
                pc += 1;
            }
            Op::Drop => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                stack.pop();
                pc += 1;
            }
            Op::Print => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let a = stack.pop().unwrap();
                writeln!(out, "{}", a.to_string()).unwrap();
                pc += 1;
            }
            Op::Jmp(l) => {
                pc = labels[l];
            }
            Op::Jz(l) => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let v = stack.pop().unwrap();
                if v.is_zero() {
                    pc = labels[l];
                } else {
                    pc += 1;
                }
            }
            Op::Call(l) => {
                if call_stack.len() >= 1000 { writeln!(out, "ERR call depth").unwrap(); break; }
                call_stack.push(pc + 1);
                pc = labels[l];
            }
            Op::Ret => {
                if call_stack.is_empty() { writeln!(out, "ERR return without call").unwrap(); break; }
                pc = call_stack.pop().unwrap();
            }
            Op::Halt => {
                break;
            }
        }
    }
}

fn is_valid_label(s: &str) -> bool {
    let mut chars = s.chars();
    match chars.next() {
        Some(c) if c.is_ascii_alphabetic() || c == '_' => {}
        _ => return false,
    }
    for c in chars {
        if !(c.is_ascii_alphanumeric() || c == '_') { return false; }
    }
    true
}

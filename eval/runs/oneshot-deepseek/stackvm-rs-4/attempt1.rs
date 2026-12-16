use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Clone, Debug)]
enum Instr {
    Push(i128), // will use BigInt-like via string, but let's use Vec<u8> for arbitrary precision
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

// For arbitrary precision integers, we'll implement a simple BigInt.
// Actually, let's use a simple representation: sign + magnitude as Vec<u32> in base 10^9.
#[derive(Clone, Debug, PartialEq, Eq)]
struct BigInt {
    neg: bool,
    digits: Vec<u32>, // little-endian, base 1_000_000_000
}

impl BigInt {
    fn zero() -> Self {
        BigInt { neg: false, digits: vec![] }
    }
    fn from_i64(v: i64) -> Self {
        if v == 0 {
            return Self::zero();
        }
        let neg = v < 0;
        let mut n = v.unsigned_abs();
        let mut digits = Vec::new();
        while n > 0 {
            digits.push((n % 1_000_000_000) as u32);
            n /= 1_000_000_000;
        }
        BigInt { neg, digits }
    }
    fn from_str(s: &str) -> Option<Self> {
        let s = s.trim();
        if s.is_empty() {
            return None;
        }
        let (neg, rest) = if let Some(r) = s.strip_prefix('-') {
            (true, r)
        } else if let Some(r) = s.strip_prefix('+') {
            (false, r)
        } else {
            (false, s)
        };
        if rest.is_empty() || !rest.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }
        // parse digits
        let mut digits = Vec::new();
        let bytes = rest.as_bytes();
        let mut i = bytes.len();
        while i > 0 {
            let start = if i >= 9 { i - 9 } else { 0 };
            let chunk = &rest[start..i];
            let val: u32 = chunk.parse().ok()?;
            digits.push(val);
            i = start;
        }
        // trim leading zeros
        while digits.len() > 1 && *digits.last().unwrap() == 0 {
            digits.pop();
        }
        if digits.len() == 1 && digits[0] == 0 {
            return Some(Self::zero());
        }
        Some(BigInt { neg, digits })
    }
    fn is_zero(&self) -> bool {
        self.digits.is_empty() || (self.digits.len() == 1 && self.digits[0] == 0)
    }
    fn to_string(&self) -> String {
        if self.is_zero() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        let mut first = true;
        for &d in self.digits.iter().rev() {
            if first {
                s.push_str(&d.to_string());
                first = false;
            } else {
                s.push_str(&format!("{:09}", d));
            }
        }
        s
    }
    fn cmp_abs(a: &[u32], b: &[u32]) -> std::cmp::Ordering {
        let a = trim(a);
        let b = trim(b);
        if a.len() != b.len() {
            return a.len().cmp(&b.len());
        }
        for i in (0..a.len()).rev() {
            if a[i] != b[i] {
                return a[i].cmp(&b[i]);
            }
        }
        std::cmp::Ordering::Equal
    }
    fn add_abs(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::new();
        let mut carry = 0u64;
        let max_len = a.len().max(b.len());
        for i in 0..max_len {
            let av = if i < a.len() { a[i] as u64 } else { 0 };
            let bv = if i < b.len() { b[i] as u64 } else { 0 };
            let sum = av + bv + carry;
            res.push((sum % 1_000_000_000) as u32);
            carry = sum / 1_000_000_000;
        }
        if carry > 0 {
            res.push(carry as u32);
        }
        res
    }
    fn sub_abs(a: &[u32], b: &[u32]) -> Vec<u32> {
        // assumes a >= b
        let mut res = Vec::new();
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let av = a[i] as i64;
            let bv = if i < b.len() { b[i] as i64 } else { 0 };
            let mut diff = av - bv - borrow;
            if diff < 0 {
                diff += 1_000_000_000;
                borrow = 1;
            } else {
                borrow = 0;
            }
            res.push(diff as u32);
        }
        while res.len() > 1 && *res.last().unwrap() == 0 {
            res.pop();
        }
        res
    }
    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let digits = Self::add_abs(&self.digits, &other.digits);
            let mut r = BigInt { neg: self.neg, digits };
            r.normalize();
            r
        } else {
            match Self::cmp_abs(&self.digits, &other.digits) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let digits = Self::sub_abs(&self.digits, &other.digits);
                    let mut r = BigInt { neg: self.neg, digits };
                    r.normalize();
                    r
                }
                std::cmp::Ordering::Less => {
                    let digits = Self::sub_abs(&other.digits, &self.digits);
                    let mut r = BigInt { neg: other.neg, digits };
                    r.normalize();
                    r
                }
            }
        }
    }
    fn neg(&self) -> BigInt {
        if self.is_zero() {
            BigInt::zero()
        } else {
            BigInt { neg: !self.neg, digits: self.digits.clone() }
        }
    }
    fn sub(&self, other: &BigInt) -> BigInt {
        self.add(&other.neg())
    }
    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() {
            return BigInt::zero();
        }
        let mut res = vec![0u64; self.digits.len() + other.digits.len()];
        for (i, &a) in self.digits.iter().enumerate() {
            let mut carry = 0u64;
            for (j, &b) in other.digits.iter().enumerate() {
                let prod = a as u64 * b as u64 + res[i + j] + carry;
                res[i + j] = prod % 1_000_000_000;
                carry = prod / 1_000_000_000;
            }
            let mut k = i + other.digits.len();
            while carry > 0 {
                let sum = res[k] + carry;
                res[k] = sum % 1_000_000_000;
                carry = sum / 1_000_000_000;
                k += 1;
            }
        }
        let mut digits: Vec<u32> = res.into_iter().map(|x| x as u32).collect();
        while digits.len() > 1 && *digits.last().unwrap() == 0 {
            digits.pop();
        }
        let mut r = BigInt { neg: self.neg != other.neg, digits };
        r.normalize();
        r
    }
    fn normalize(&mut self) {
        while self.digits.len() > 1 && *self.digits.last().unwrap() == 0 {
            self.digits.pop();
        }
        if self.digits.is_empty() || (self.digits.len() == 1 && self.digits[0] == 0) {
            self.neg = false;
            self.digits = vec![];
        }
    }
    fn div_mod(&self, other: &BigInt) -> (BigInt, BigInt) {
        // Truncated toward zero
        if other.is_zero() {
            panic!("division by zero");
        }
        if self.is_zero() {
            return (BigInt::zero(), BigInt::zero());
        }
        let neg_q = self.neg != other.neg;
        let a = BigInt { neg: false, digits: self.digits.clone() };
        let b = BigInt { neg: false, digits: other.digits.clone() };
        // Long division
        let mut q_digits = vec![0u32; a.digits.len()];
        let mut rem = BigInt::zero();
        for i in (0..a.digits.len()).rev() {
            // rem = rem * 10^9 + a.digits[i]
            rem.digits.insert(0, a.digits[i]);
            rem.normalize();
            // find q digit
            let mut lo = 0u64;
            let mut hi = 1_000_000_000u64 - 1;
            while lo < hi {
                let mid = (lo + hi + 1) / 2;
                let prod = b.mul_small(mid);
                if BigInt::cmp_abs(&prod.digits, &rem.digits) != std::cmp::Ordering::Greater {
                    lo = mid;
                } else {
                    hi = mid - 1;
                }
            }
            q_digits[i] = lo as u32;
            let prod = b.mul_small(lo);
            rem = rem.sub(&prod);
        }
        while q_digits.len() > 1 && *q_digits.last().unwrap() == 0 {
            q_digits.pop();
        }
        let mut q = BigInt { neg: neg_q, digits: q_digits };
        q.normalize();
        let mut r = rem;
        r.neg = self.neg;
        r.normalize();
        (q, r)
    }
    fn mul_small(&self, m: u64) -> BigInt {
        if m == 0 || self.is_zero() {
            return BigInt::zero();
        }
        let mut res = Vec::new();
        let mut carry = 0u64;
        for &d in &self.digits {
            let prod = d as u64 * m + carry;
            res.push((prod % 1_000_000_000) as u32);
            carry = prod / 1_000_000_000;
        }
        while carry > 0 {
            res.push((carry % 1_000_000_000) as u32);
            carry /= 1_000_000_000;
        }
        BigInt { neg: self.neg, digits: res }
    }
    fn cmp(&self, other: &BigInt) -> std::cmp::Ordering {
        if self.neg != other.neg {
            return if self.neg { std::cmp::Ordering::Less } else { std::cmp::Ordering::Greater };
        }
        let ord = Self::cmp_abs(&self.digits, &other.digits);
        if self.neg {
            ord.reverse()
        } else {
            ord
        }
    }
}

fn trim(v: &[u32]) -> &[u32] {
    let mut end = v.len();
    while end > 1 && v[end - 1] == 0 {
        end -= 1;
    }
    &v[..end]
}

fn is_valid_label(s: &str) -> bool {
    let mut chars = s.chars();
    match chars.next() {
        Some(c) if c.is_ascii_alphabetic() || c == '_' => {}
        _ => return false,
    }
    chars.all(|c| c.is_ascii_alphanumeric() || c == '_')
}

fn is_valid_int(s: &str) -> bool {
    let s = s.trim();
    if s.is_empty() {
        return false;
    }
    let rest = if let Some(r) = s.strip_prefix('-') { r } else { s };
    !rest.is_empty() && rest.chars().all(|c| c.is_ascii_digit())
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut instrs: Vec<Instr> = Vec::new();
    let mut bad_instr_line: Option<usize> = None;
    let mut duplicate = false;
    let mut line_no = 0usize;

    for raw_line in input.lines() {
        line_no += 1;
        let line = match raw_line.find('#') {
            Some(idx) => &raw_line[..idx],
            None => raw_line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }

        if let Some(rest) = line.strip_suffix(':') {
            if is_valid_label(rest) {
                let idx = instrs.len();
                if labels.contains_key(rest) {
                    duplicate = true;
                } else {
                    labels.insert(rest.to_string(), idx);
                }
                continue;
            }
        }

        let parts: Vec<&str> = line.split_whitespace().collect();
        let opcode = parts[0];
        let operands = &parts[1..];

        let instr = match opcode {
            "push" => {
                if operands.len() != 1 || !is_valid_int(operands[0]) {
                    None
                } else {
                    Some(Instr::Push(BigInt::from_str(operands[0]).unwrap()))
                }
            }
            "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over"
            | "drop" | "print" | "ret" | "halt" => {
                if !operands.is_empty() {
                    None
                } else {
                    Some(match opcode {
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
                    })
                }
            }
            "jmp" | "jz" | "call" => {
                if operands.len() != 1 {
                    None
                } else {
                    Some(match opcode {
                        "jmp" => Instr::Jmp(operands[0].to_string()),
                        "jz" => Instr::Jz(operands[0].to_string()),
                        "call" => Instr::Call(operands[0].to_string()),
                        _ => unreachable!(),
                    })
                }
            }
            _ => None,
        };

        match instr {
            Some(i) => instrs.push(i),
            None => {
                if bad_instr_line.is_none() {
                    bad_instr_line = Some(line_no);
                }
                instrs.push(Instr::Halt); // placeholder
            }
        }
    }

    // Validation order: duplicate label, then bad instruction, then unknown label
    if duplicate {
        println!("ERR duplicate label");
        return;
    }
    if bad_instr_line.is_some() {
        println!("ERR bad instruction");
        return;
    }

    // Check unknown labels
    for instr in &instrs {
        let label = match instr {
            Instr::Jmp(l) | Instr::Jz(l) | Instr::Call(l) => Some(l),
            _ => None,
        };
        if let Some(l) = label {
            if !labels.contains_key(l) {
                println!("ERR unknown label");
                return;
            }
        }
    }

    // Execute
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut ip: usize = 0;
    let mut steps: u64 = 0;
    let mut output = String::new();

    loop {
        if ip >= instrs.len() {
            break;
        }
        steps += 1;
        if steps > 100000 {
            output.push_str("ERR step limit\n");
            break;
        }
        match &instrs[ip] {
            Instr::Push(v) => {
                stack.push(v.clone());
                ip += 1;
            }
            Instr::Add => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.add(&b));
                ip += 1;
            }
            Instr::Sub => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.sub(&b));
                ip += 1;
            }
            Instr::Mul => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.mul(&b));
                ip += 1;
            }
            Instr::Div => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b.is_zero() {
                    output.push_str("ERR division by zero\n");
                    break;
                }
                let (q, _) = a.div_mod(&b);
                stack.push(q);
                ip += 1;
            }
            Instr::Mod => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b.is_zero() {
                    output.push_str("ERR division by zero\n");
                    break;
                }
                let (_, r) = a.div_mod(&b);
                stack.push(r);
                ip += 1;
            }
            Instr::Lt => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let res = if a.cmp(&b) == std::cmp::Ordering::Less {
                    BigInt::from_i64(1)
                } else {
                    BigInt::from_i64(0)
                };
                stack.push(res);
                ip += 1;
            }
            Instr::Eq => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let res = if a.cmp(&b) == std::cmp::Ordering::Equal {
                    BigInt::from_i64(1)
                } else {
                    BigInt::from_i64(0)
                };
                stack.push(res);
                ip += 1;
            }
            Instr::Dup => {
                if stack.is_empty() {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let top = stack.last().unwrap().clone();
                stack.push(top);
                ip += 1;
            }
            Instr::Swap => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let len = stack.len();
                stack.swap(len - 1, len - 2);
                ip += 1;
            }
            Instr::Over => {
                if stack.len() < 2 {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let len = stack.len();
                let second = stack[len - 2].clone();
                stack.push(second);
                ip += 1;
            }
            Instr::Drop => {
                if stack.is_empty() {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                stack.pop();
                ip += 1;
            }
            Instr::Print => {
                if stack.is_empty() {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack.pop().unwrap();
                output.push_str(&v.to_string());
                output.push('\n');
                ip += 1;
            }
            Instr::Jmp(l) => {
                ip = *labels.get(l).unwrap();
            }
            Instr::Jz(l) => {
                if stack.is_empty() {
                    output.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack.pop().unwrap();
                if v.is_zero() {
                    ip = *labels.get(l).unwrap();
                } else {
                    ip += 1;
                }
            }
            Instr::Call(l) => {
                if call_stack.len() >= 1000 {
                    output.push_str("ERR call depth\n");
                    break;
                }
                call_stack.push(ip + 1);
                ip = *labels.get(l).unwrap();
            }
            Instr::Ret => {
                if call_stack.is_empty() {
                    output.push_str("ERR return without call\n");
                    break;
                }
                ip = call_stack.pop().unwrap();
            }
            Instr::Halt => {
                break;
            }
        }
    }

    print!("{}", output);
}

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
enum Instr {
    Label(String),
    Op(Op),
}

fn is_label_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}
fn is_label_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}

fn parse_label_def(s: &str) -> Option<String> {
    // s ends with ':' and has no spaces
    if !s.ends_with(':') {
        return None;
    }
    let name = &s[..s.len() - 1];
    if name.is_empty() {
        return None;
    }
    let mut chars = name.chars();
    let first = chars.next().unwrap();
    if !is_label_start(first) {
        return None;
    }
    if !chars.all(is_label_char) {
        return None;
    }
    Some(name.to_string())
}

fn parse_push_int(s: &str) -> Option<String> {
    // validate integer: optional leading '-', then digits
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    let mut i = 0;
    if bytes[0] == b'-' {
        i = 1;
        if bytes.len() == 1 {
            return None;
        }
    }
    while i < bytes.len() {
        if !bytes[i].is_ascii_digit() {
            return None;
        }
        i += 1;
    }
    Some(s.to_string())
}

fn parse_op(line: &str) -> Option<Op> {
    let parts: Vec<&str> = line.split_whitespace().collect();
    if parts.is_empty() {
        return None;
    }
    let op = parts[0];
    let args = &parts[1..];
    match op {
        "push" => {
            if args.len() != 1 {
                return None;
            }
            let v = parse_push_int(args[0])?;
            Some(Op::Push(v))
        }
        "add" => if args.is_empty() { Some(Op::Add) } else { None },
        "sub" => if args.is_empty() { Some(Op::Sub) } else { None },
        "mul" => if args.is_empty() { Some(Op::Mul) } else { None },
        "div" => if args.is_empty() { Some(Op::Div) } else { None },
        "mod" => if args.is_empty() { Some(Op::Mod) } else { None },
        "lt" => if args.is_empty() { Some(Op::Lt) } else { None },
        "eq" => if args.is_empty() { Some(Op::Eq) } else { None },
        "dup" => if args.is_empty() { Some(Op::Dup) } else { None },
        "swap" => if args.is_empty() { Some(Op::Swap) } else { None },
        "over" => if args.is_empty() { Some(Op::Over) } else { None },
        "drop" => if args.is_empty() { Some(Op::Drop) } else { None },
        "print" => if args.is_empty() { Some(Op::Print) } else { None },
        "jmp" => {
            if args.len() != 1 { return None; }
            Some(Op::Jmp(args[0].to_string()))
        }
        "jz" => {
            if args.len() != 1 { return None; }
            Some(Op::Jz(args[0].to_string()))
        }
        "call" => {
            if args.len() != 1 { return None; }
            Some(Op::Call(args[0].to_string()))
        }
        "ret" => if args.is_empty() { Some(Op::Ret) } else { None },
        "halt" => if args.is_empty() { Some(Op::Halt) } else { None },
        _ => None,
    }
}

fn label_ref(op: &Op) -> Option<&str> {
    match op {
        Op::Jmp(l) | Op::Jz(l) | Op::Call(l) => Some(l),
        _ => None,
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Lex lines
    let mut items: Vec<Instr> = Vec::new();
    for raw_line in input.lines() {
        let line = match raw_line.find('#') {
            Some(pos) => &raw_line[..pos],
            None => raw_line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        if let Some(name) = parse_label_def(line) {
            items.push(Instr::Label(name));
        } else {
            match parse_op(line) {
                Some(op) => items.push(Instr::Op(op)),
                None => {
                    // bad instruction - but we must check duplicate labels first
                    // across whole program, then instructions in order.
                    // We'll defer: record as bad instruction marker.
                    items.push(Instr::Op(Op::Halt)); // placeholder, handled via flag
                    // Actually need to keep track. Let's restructure.
                    // We'll use a special approach below.
                    // For simplicity, mark with a sentinel: we'll store as Err.
                    // Rewrite: use enum variant.
                    // (Handled below by re-parsing.)
                    // To avoid mess, let's just push a marker.
                    // We'll use Op::Push with invalid marker? Better: separate vector.
                    // Simplify: redo with Result.
                    // We'll fix by using a different structure.
                    // For now, push a special marker using unknown opcode impossible.
                    // Let's just use a separate errors vector.
                    // Actually rewrite the loop cleanly.
                    // (fall through)
                    // We'll push a placeholder and handle via bad flag.
                    // Let's use a Vec<Result<Instr, ()>> instead.
                    // Rewriting below.
                    // This code path won't be used because we rewrite.
                    // But to compile, push something.
                    items.push(Instr::Op(Op::Halt));
                }
            }
        }
    }

    // The above has issues; let's redo properly.
    // Clear and redo.
    items.clear();

    let mut bad_instruction = false;

    for raw_line in input.lines() {
        let line = match raw_line.find('#') {
            Some(pos) => &raw_line[..pos],
            None => raw_line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        if let Some(name) = parse_label_def(line) {
            items.push(Instr::Label(name));
        } else {
            match parse_op(line) {
                Some(op) => items.push(Instr::Op(op)),
                None => {
                    bad_instruction = true;
                    // push placeholder
                    items.push(Instr::Op(Op::Halt));
                }
            }
        }
    }

    // Check duplicate labels
    let mut label_map: HashMap<String, usize> = HashMap::new();
    let mut dup = false;
    for item in &items {
        if let Instr::Label(name) = item {
            if label_map.contains_key(name) {
                dup = true;
                break;
            }
            label_map.insert(name.clone(), 0);
        }
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    if dup {
        writeln!(out, "ERR duplicate label").unwrap();
        return;
    }

    // Build instruction list (only ops) and label -> instruction index
    let mut ops: Vec<Op> = Vec::new();
    let mut labels: HashMap<String, usize> = HashMap::new();
    for item in &items {
        match item {
            Instr::Label(name) => {
                labels.insert(name.clone(), ops.len());
            }
            Instr::Op(op) => {
                ops.push(op.clone());
            }
        }
    }

    // Validate instructions
    if bad_instruction {
        writeln!(out, "ERR bad instruction").unwrap();
        return;
    }

    for op in &ops {
        if let Some(l) = label_ref(op) {
            if !labels.contains_key(l) {
                writeln!(out, "ERR unknown label").unwrap();
                return;
            }
        }
    }

    // Execution
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: u64 = 0;

    loop {
        if pc >= ops.len() {
            break;
        }
        steps += 1;
        if steps > 100000 {
            writeln!(out, "ERR step limit").unwrap();
            break;
        }
        let op = &ops[pc];
        let mut next_pc = pc + 1;
        match op {
            Op::Push(s) => {
                stack.push(BigInt::from_str(s));
            }
            Op::Add => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.add(&b));
            }
            Op::Sub => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.sub(&b));
            }
            Op::Mul => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.mul(&b));
            }
            Op::Div => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b.is_zero() {
                    writeln!(out, "ERR division by zero").unwrap();
                    break;
                }
                stack.push(a.div(&b));
            }
            Op::Mod => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b.is_zero() {
                    writeln!(out, "ERR division by zero").unwrap();
                    break;
                }
                stack.push(a.modulo(&b));
            }
            Op::Lt => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a.lt(&b) { BigInt::from_i64(1) } else { BigInt::from_i64(0) });
            }
            Op::Eq => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a.eq(&b) { BigInt::from_i64(1) } else { BigInt::from_i64(0) });
            }
            Op::Dup => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let a = stack.last().unwrap().clone();
                stack.push(a);
            }
            Op::Swap => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let n = stack.len();
                stack.swap(n - 1, n - 2);
            }
            Op::Over => {
                if stack.len() < 2 { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let a = stack[stack.len() - 2].clone();
                stack.push(a);
            }
            Op::Drop => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                stack.pop();
            }
            Op::Print => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let v = stack.pop().unwrap();
                writeln!(out, "{}", v.to_string()).unwrap();
            }
            Op::Jmp(l) => {
                next_pc = labels[l];
            }
            Op::Jz(l) => {
                if stack.is_empty() { writeln!(out, "ERR stack underflow").unwrap(); break; }
                let v = stack.pop().unwrap();
                if v.is_zero() {
                    next_pc = labels[l];
                }
            }
            Op::Call(l) => {
                if call_stack.len() >= 1000 {
                    writeln!(out, "ERR call depth").unwrap();
                    break;
                }
                call_stack.push(pc + 1);
                next_pc = labels[l];
            }
            Op::Ret => {
                if call_stack.is_empty() {
                    writeln!(out, "ERR return without call").unwrap();
                    break;
                }
                next_pc = call_stack.pop().unwrap();
            }
            Op::Halt => {
                break;
            }
        }
        pc = next_pc;
    }
}

// Simple big integer implementation for unbounded integers
#[derive(Clone, Debug)]
struct BigInt {
    neg: bool,
    digits: Vec<u8>, // little-endian base 10, no leading zeros (except zero = empty or [0])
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
        let mut n = if neg { (v as i128).unsigned_abs() as u128 } else { v as u128 };
        let mut digits = Vec::new();
        while n > 0 {
            digits.push((n % 10) as u8);
            n /= 10;
        }
        BigInt { neg, digits }
    }

    fn from_str(s: &str) -> Self {
        let mut neg = false;
        let mut chars = s.chars().peekable();
        if let Some(&c) = chars.peek() {
            if c == '-' {
                neg = true;
                chars.next();
            }
        }
        let mut digits: Vec<u8> = chars.map(|c| c.to_digit(10).unwrap() as u8).collect();
        digits.reverse();
        // remove leading zeros (which are at the end after reverse)
        while digits.len() > 1 && *digits.last().unwrap() == 0 {
            digits.pop();
        }
        if digits.len() == 1 && digits[0] == 0 {
            digits.clear();
        }
        if digits.is_empty() {
            neg = false;
        }
        BigInt { neg, digits }
    }

    fn is_zero(&self) -> bool {
        self.digits.is_empty()
    }

    fn to_string(&self) -> String {
        if self.digits.is_empty() {
            return "0".to_string();
        }
        let mut s = String::new();
        if self.neg {
            s.push('-');
        }
        for &d in self.digits.iter().rev() {
            s.push((b'0' + d) as char);
        }
        s
    }

    fn cmp_abs(&self, other: &BigInt) -> std::cmp::Ordering {
        if self.digits.len() != other.digits.len() {
            return self.digits.len().cmp(&other.digits.len());
        }
        for i in (0..self.digits.len()).rev() {
            if self.digits[i] != other.digits[i] {
                return self.digits[i].cmp(&other.digits[i]);
            }
        }
        std::cmp::Ordering::Equal
    }

    fn add_abs(a: &[u8], b: &[u8]) -> Vec<u8> {
        let mut result = Vec::new();
        let mut carry = 0u8;
        let n = a.len().max(b.len());
        for i in 0..n {
            let da = if i < a.len() { a[i] } else { 0 };
            let db = if i < b.len() { b[i] } else { 0 };
            let sum = da + db + carry;
            result.push(sum % 10);
            carry = sum / 10;
        }
        if carry > 0 {
            result.push(carry);
        }
        result
    }

    // assumes a >= b
    fn sub_abs(a: &[u8], b: &[u8]) -> Vec<u8> {
        let mut result = Vec::new();
        let mut borrow = 0i8;
        for i in 0..a.len() {
            let da = a[i] as i8;
            let db = if i < b.len() { b[i] as i8 } else { 0 };
            let mut diff = da - db - borrow;
            if diff < 0 {
                diff += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push(diff as u8);
        }
        while result.len() > 1 && *result.last().unwrap() == 0 {
            result.pop();
        }
        if result.len() == 1 && result[0] == 0 {
            result.clear();
        }
        result
    }

    fn add(&self, other: &BigInt) -> BigInt {
        if self.neg == other.neg {
            let digits = Self::add_abs(&self.digits, &other.digits);
            let mut r = BigInt { neg: self.neg, digits };
            if r.digits.is_empty() { r.neg = false; }
            r
        } else {
            match self.cmp_abs(other) {
                std::cmp::Ordering::Equal => BigInt::zero(),
                std::cmp::Ordering::Greater => {
                    let digits = Self::sub_abs(&self.digits, &other.digits);
                    let mut r = BigInt { neg: self.neg, digits };
                    if r.digits.is_empty() { r.neg = false; }
                    r
                }
                std::cmp::Ordering::Less => {
                    let digits = Self::sub_abs(&other.digits, &self.digits);
                    let mut r = BigInt { neg: other.neg, digits };
                    if r.digits.is_empty() { r.neg = false; }
                    r
                }
            }
        }
    }

    fn sub(&self, other: &BigInt) -> BigInt {
        let neg_other = BigInt { neg: !other.neg, digits: other.digits.clone() };
        self.add(&neg_other)
    }

    fn mul(&self, other: &BigInt) -> BigInt {
        if self.is_zero() || other.is_zero() {
            return BigInt::zero();
        }
        let mut result = vec![0u8; self.digits.len() + other.digits.len()];
        for i in 0..self.digits.len() {
            let mut carry = 0u32;
            for j in 0..other.digits.len() {
                let prod = result[i + j] as u32 + self.digits[i] as u32 * other.digits[j] as u32 + carry;
                result[i + j] = (prod % 10) as u8;
                carry = prod / 10;
            }
            let mut k = i + other.digits.len();
            while carry > 0 {
                let sum = result[k] as u32 + carry;
                result[k] = (sum % 10) as u8;
                carry = sum / 10;
                k += 1;
            }
        }
        while result.len() > 1 && *result.last().unwrap() == 0 {
            result.pop();
        }
        if result.len() == 1 && result[0] == 0 {
            result.clear();
        }
        let neg = self.neg != other.neg;
        let mut r = BigInt { neg, digits: result };
        if r.digits.is_empty() { r.neg = false; }
        r
    }

    // Truncated division toward zero
    fn div(&self, other: &BigInt) -> BigInt {
        let (q, _) = self.div_mod(other);
        q
    }

    // Remainder with sign of dividend
    fn modulo(&self, other: &BigInt) -> BigInt {
        let (_, r) = self.div_mod(other);
        r
    }

    fn div_mod(&self, other: &BigInt) -> (BigInt, BigInt) {
        // other != 0
        if self.is_zero() {
            return (BigInt::zero(), BigInt::zero());
        }
        let abs_self = BigInt { neg: false, digits: self.digits.clone() };
        let abs_other = BigInt { neg: false, digits: other.digits.clone() };
        let (abs_q, abs_r) = Self::div_mod_abs(&abs_self, &abs_other);
        let q_neg = self.neg != other.neg;
        let r_neg = self.neg;
        let mut q = BigInt { neg: q_neg, digits: abs_q.digits };
        if q.digits.is_empty() { q.neg = false; }
        let mut r = BigInt { neg: r_neg, digits: abs_r.digits };
        if r.digits.is_empty() { r.neg = false; }
        (q, r)
    }

    fn div_mod_abs(a: &BigInt, b: &BigInt) -> (BigInt, BigInt) {
        // a, b non-negative, b > 0
        if a.cmp_abs(b) == std::cmp::Ordering::Less {
            return (BigInt::zero(), a.clone());
        }
        // Long division
        let mut quotient_digits = vec![0u8; a.digits.len()];
        let mut remainder = BigInt::zero();
        for i in (0..a.digits.len()).rev() {
            // remainder = remainder * 10 + a.digits[i]
            // multiply by 10
            if !remainder.is_zero() {
                let mut new_digits = vec![0u8];
                new_digits.extend_from_slice(&remainder.digits);
                remainder.digits = new_digits;
            }
            // add a.digits[i]
            if remainder.digits.is_empty() {
                if a.digits[i] != 0 {
                    remainder.digits.push(a.digits[i]);
                }
            } else {
                let mut carry = a.digits[i] as u32;
                let mut j = 0;
                while carry > 0 {
                    if j >= remainder.digits.len() {
                        remainder.digits.push(0);
                    }
                    let sum = remainder.digits[j] as u32 + carry;
                    remainder.digits[j] = (sum % 10) as u8;
                    carry = sum / 10;
                    j += 1;
                }
            }
            // find digit d such that b*d <= remainder < b*(d+1)
            let mut d = 0u8;
            for cand in (1..=9).rev() {
                let prod = b.mul(&BigInt::from_i64(cand as i64));
                if prod.cmp_abs(&remainder) != std::cmp::Ordering::Greater {
                    d = cand;
                    break;
                }
            }
            if d > 0 {
                let prod = b.mul(&BigInt::from_i64(d as i64));
                remainder = remainder.sub(&prod);
            }
            quotient_digits[i] = d;
        }
        while quotient_digits.len() > 1 && *quotient_digits.last().unwrap() == 0 {
            quotient_digits.pop();
        }
        if quotient_digits.len() == 1 && quotient_digits[0] == 0 {
            quotient_digits.clear();
        }
        (BigInt { neg: false, digits: quotient_digits }, remainder)
    }

    fn lt(&self, other: &BigInt) -> bool {
        if self.neg && !other.neg {
            return true;
        }
        if !self.neg && other.neg {
            return false;
        }
        if self.neg {
            // both negative: compare absolute values reversed
            other.cmp_abs(self) == std::cmp::Ordering::Greater
        } else {
            self.cmp_abs(other) == std::cmp::Ordering::Less
        }
    }

    fn eq(&self, other: &BigInt) -> bool {
        self.neg == other.neg && self.digits == other.digits
    }
}

```rust
use std::io::{self, Read, Write};
use std::collections::HashMap;

// Simple BigInt implementation using Vec<u32> base 1e9
#[derive(Clone, PartialEq, Eq)]
struct BigInt {
    sign: i8, // -1, 0, 1
    mag: Vec<u32>, // magnitude, least significant first
}

const BASE: u64 = 1_000_000_000;

impl BigInt {
    fn zero() -> Self {
        BigInt { sign: 0, mag: vec![] }
    }

    fn is_zero(&self) -> bool {
        self.sign == 0 || self.mag.is_empty()
    }

    fn from_str(s: &str) -> Option<Self> {
        let s = s.trim();
        if s.is_empty() { return None; }
        
        let mut idx = 0;
        let mut sign = 1i8;
        if s.starts_with('-') {
            sign = -1;
            idx = 1;
        } else if s.starts_with('+') {
            idx = 1;
        }
        
        let rest = &s[idx..];
        if rest.is_empty() { return None; }
        
        // Check all chars are digits
        for c in rest.chars() {
            if !c.is_ascii_digit() { return None; }
        }
        
        let mut mag = Vec::new();
        let bytes = rest.as_bytes();
        let len = bytes.len();
        
        // Process from right to left in chunks of 9
        let mut start = len;
        while start > 0 {
            let end = start;
            let begin = if start >= 9 { start - 9 } else { 0 };
            
            let chunk_str = std::str::from_utf8(&bytes[begin..end]).unwrap();
            let val: u32 = chunk_str.parse().unwrap();
            mag.push(val);
            
            start = begin;
        }
        
        // Remove leading zeros (which are at the end of the vector since we pushed LSB first? 
        // No, we pushed most significant chunk last. So index 0 is least significant.
        // The last element in `mag` corresponds to the most significant part of the string.
        // If the string had leading zeros, e.g., "0001", mag will be [1]. 
        // Wait, "0001" -> chunk "0001" -> val 1. mag=[1]. Correct.
        // "0" -> val 0. mag=[0]. We should normalize this to empty or keep as 0?
        // Let's normalize: if all elements are 0, set sign to 0 and mag to empty.
        
        while mag.last() == Some(&0) && mag.len() > 1 {
            mag.pop();
        }
        
        if mag.is_empty() || (mag.len() == 1 && mag[0] == 0) {
            return Some(Self::zero());
        }
        
        Some(BigInt { sign, mag })
    }

    fn cmp_mag(a: &[u32], b: &[u32]) -> std::cmp::Ordering {
        if a.len() != b.len() {
            return a.len().cmp(&b.len());
        }
        for i in (0..a.len()).rev() {
            match a[i].cmp(&b[i]) {
                std::cmp::Ordering::Equal => continue,
                ord => return ord,
            }
        }
        std::cmp::Ordering::Equal
    }

    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        if self.sign != other.sign {
            return self.sign.cmp(&other.sign);
        }
        if self.sign == 0 { return std::cmp::Ordering::Equal; }
        let ord = Self::cmp_mag(&self.mag, &other.mag);
        if self.sign < 0 { ord.reverse() } else { ord }
    }

    fn add_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        let mut res = Vec::with_capacity(a.len().max(b.len()) + 1);
        let mut carry = 0u64;
        let len = a.len().max(b.len());
        for i in 0..len {
            let da = if i < a.len() { a[i] as u64 } else { 0 };
            let db = if i < b.len() { b[i] as u64 } else { 0 };
            let sum = da + db + carry;
            res.push((sum % BASE) as u32);
            carry = sum / BASE;
        }
        if carry > 0 {
            res.push(carry as u32);
        }
        res
    }

    fn sub_mag(a: &[u32], b: &[u32]) -> Vec<u32> {
        // Assumes a >= b
        let mut res = Vec::with_capacity(a.len());
        let mut borrow = 0i64;
        for i in 0..a.len() {
            let da = a[i] as i64;
            let db = if i < b.len() { b[i] as i64 } else { 0 };
            let mut diff = da - db - borrow;
            if diff < 0 {
                diff += BASE as i64;
                borrow = 1;
            } else {
                borrow = 0;
            }
            res.push(diff as u32);
        }
        while res.last() == Some(&0) && res.len() > 1 {
            res.pop();
        }
        if res.is_empty() { res.push(0); }
        res
    }

    fn add(&self, other: &Self) -> Self {
        if self.is_zero() { return other.clone(); }
        if other.is_zero() { return self.clone(); }
        
        if self.sign == other.sign {
            let mag = Self::add_mag(&self.mag, &other.mag);
            BigInt { sign: self.sign, mag }
        } else {
            let cmp = Self::cmp_mag(&self.mag, &other.mag);
            match cmp {
                std::cmp::Ordering::Equal => Self::zero(),
                std::cmp::Ordering::Greater => {
                    let mag = Self::sub_mag(&self.mag, &other.mag);
                    BigInt { sign: self.sign, mag }
                }
                std::cmp::Ordering::Less => {
                    let mag = Self::sub_mag(&other.mag, &self.mag);
                    BigInt { sign: other.sign, mag }
                }
            }
        }
    }

    fn sub(&self, other: &Self) -> Self {
        let neg_other = BigInt { sign: -other.sign, mag: other.mag.clone() };
        self.add(&neg_other)
    }

    fn mul(&self, other: &Self) -> Self {
        if self.is_zero() || other.is_zero() { return Self::zero(); }
        
        let mut res = vec![0u64; self.mag.len() + other.mag.len()];
        for i in 0..self.mag.len() {
            for j in 0..other.mag.len() {
                let prod = (self.mag[i] as u64) * (other.mag[j] as u64);
                res[i + j] += prod;
            }
        }
        
        let mut carry = 0u64;
        for k in 0..res.len() {
            let total = res[k] + carry;
            res[k] = (total % BASE) as u32;
            carry = total / BASE;
        }
        
        let mut final_mag: Vec<u32> = res.into_iter().map(|x| x as u32).collect();
        while final_mag.last() == Some(&0) && final_mag.len() > 1 {
            final_mag.pop();
        }
        if final_mag.is_empty() { final_mag.push(0); }

        BigInt { sign: self.sign * other.sign, mag: final_mag }
    }

    fn div_mod(&self, other: &Self) -> Result<(Self, Self), &'static str> {
        if other.is_zero() { return Err("division by zero"); }
        if self.is_zero() { return Ok((Self::zero(), Self::zero())); }
        
        let abs_self = BigInt { sign: 1, mag: self.mag.clone() };
        let abs_other = BigInt { sign: 1, mag: other.mag.clone() };
        
        let (q_mag, r_mag) = Self::div_mod_mag(&abs_self.mag, &abs_other.mag);
        
        let q_sign = self.sign * other.sign;
        let r_sign = self.sign;
        
        let q = if q_mag.iter().all(|&x| x==0) { Self::zero() } else { BigInt { sign: q_sign, mag: q_mag } };
        let r = if r_mag.iter().all(|&x| x==0) { Self::zero() } else { BigInt { sign: r_sign, mag: r_mag } };
        
        Ok((q, r))
    }

    fn div_mod_mag(a: &[u32], b: &[u32]) -> (Vec<u32>, Vec<u32>) {
        if a.len() < b.len() {
            return (vec![0], a.to_vec());
        }
        if a.len() == b.len() {
             match Self::cmp_mag(a, b) {
                 std::cmp::Ordering::Less => return (vec![0], a.to_vec()),
                 _ => {}
             }
        }
        
        let mut rem = vec![0u64; a.len()];
        for i in 0..a.len() {
            rem[i] = a[i] as u64;
        }
        
        let mut quo = vec![0u32; a.len() - b.len() + 1];
        
        for i in (0..quo.len()).rev() {
            let mut low = 0u32;
            let mut high = BASE as u32 - 1;
            
            // Estimate upper bound
            let rem_hi = if i + b.len() < rem.len() { rem[i + b.len()] } else { 0 };
            let rem_next = if i + b.len() > 0 { rem[i + b.len() - 1] } else { 0 };
            let b_hi = b[b.len() - 1];
            
            if b_hi > 0 {
                 let est = ((rem_hi * BASE + rem_next) / b_hi as u64).min(BASE - 1);
                 high = est as u32;
            }
            
            while low < high {
                let mid = (low + high + 1) / 2;
                if Self::mul_le(mid, b, &rem[i..]) {
                    low = mid;
                } else {
                    high = mid - 1;
                }
            }
            
            quo[i] = low;
            if low > 0 {
                Self::sub_mul(low, b, &mut rem[i..]);
            }
        }
        
        while quo.last() == Some(&0) && quo.len() > 1 {
            quo.pop();
        }
        if quo.is_empty() { quo.push(0); }
        
        let mut r_vec: Vec<u32> = rem.into_iter().map(|x| x as u32).collect();
        while r_vec.last() == Some(&0) && r_vec.len() > 1 {
            r_vec.pop();
        }
        if r_vec.is_empty() { r_vec.push(0); }
        
        (quo, r_vec)
    }
    
    fn mul_le(digit: u32, b: &[u32], rem_slice: &[u64]) -> bool {
        let mut carry = 0u64;
        for i in 0..b.len() {
            let prod = (digit as u64) * (b[i] as u64) + carry;
            let p_low = prod % BASE;
            carry = prod / BASE;
            
            if i >= rem_slice.len() {
                return false;
            }
            
            if p_low > rem_slice[i] {
                return false;
            } else if p_low < rem_slice[i] {
                return true;
            }
        }
        
        let mut j = b.len();
        while carry > 0 {
            if j >= rem_slice.len() {
                return false;
            }
            if carry > rem_slice[j] {
                return false;
            } else if carry < rem_slice[j] {
                return true;
            }
            carry = 0;
            j += 1;
        }
        
        return true;
    }
    
    fn sub_mul(digit: u32, b: &[u32], rem_slice: &mut [u64]) {
        let mut borrow = 0i64;
        for i in 0..b.len() {
            let prod = (digit as u64) * (b[i] as u64) + borrow as u64;
            let p_low = prod % BASE;
            borrow = (prod / BASE) as i64;
            
            if rem_slice[i] < p_low {
                rem_slice[i] += BASE;
                borrow += 1;
            }
            rem_slice[i] -= p_low;
        }
        
        let mut j = b.len();
        while borrow > 0 {
            if j >= rem_slice.len() {
                panic!("Subtraction underflow");
            }
            if rem_slice[j] < borrow as u64 {
                rem_slice[j] += BASE;
                borrow += 1;
            }
            rem_slice[j] -= borrow as u64;
            borrow = 0;
            j += 1;
        }
    }

    fn to_string(&self) -> String {
        if self.is_zero() { return "0".to_string(); }
        let mut s = String::new();
        if self.sign < 0 { s.push('-'); }
        
        if let Some(&last) = self.mag.last() {
             s.push_str(&last.to_string());
        }
        
        for i in (0..self.mag.len()-1).rev() {
            s.push_str(&format!("{:09}", self.mag[i]));
        }
        s
    }
}

#[derive(Clone)]
enum Op {
    Push(BigInt),
    Add, Sub, Mul, Div, Mod,
    Lt, Eq,
    Dup, Swap, Over, Drop, Print,
    Jmp(String), Jz(String), Call(String), Ret, Halt,
}

fn is_valid_label(name: &str) -> bool {
    if name.is_empty() { return false; }
    let mut chars = name.chars();
    if let Some(first) = chars.next() {
        if !(first.is_alphabetic() || first == '_') { return false; }
    }
    for c in chars {
        if !(c.is_alphanumeric() || c == '_') { return false; }
    }
    true
}

fn parse_instruction(line: &str) -> Result<Op, ()> {
    let parts: Vec<&str> = line.split_whitespace().collect();
    if parts.is_empty() { return Err(()); }
    
    let opcode = parts[0];
    match opcode {
        "push" => {
            if parts.len() != 2 { return Err(()); }
            let num = BigInt::from_str(parts[1]).ok_or(())?;
            Ok(Op::Push(num))
        },
        "add" => if parts.len() == 1 { Ok(Op::Add) } else { Err(()) },
        "sub" => if parts.len() == 1 { Ok(Op::Sub) } else { Err(()) },
        "mul" => if parts.len() == 1 { Ok(Op::Mul) } else { Err(()) },
        "div" => if parts.len() == 1 { Ok(Op::Div) } else { Err(()) },
        "mod" => if parts.len() == 1 { Ok(Op::Mod) } else { Err(()) },
        "lt" => if parts.len() == 1 { Ok(Op::Lt) } else { Err(()) },
        "eq" => if parts.len() == 1 { Ok(Op::Eq) } else { Err(()) },
        "dup" => if parts.len() == 1 { Ok(Op::Dup) } else { Err(()) },
        "swap" => if parts.len() == 1 { Ok(Op::Swap) } else { Err(()) },
        "over" => if parts.len() == 1 { Ok(Op::Over) } else { Err(()) },
        "drop" => if parts.len() == 1 { Ok(Op::Drop) } else { Err(()) },
        "print" => if parts.len() == 1 { Ok(Op::Print) } else { Err(()) },
        "jmp" => {
            if parts.len() != 2 { return Err(()); }
            Ok(Op::Jmp(parts[1].to_string()))
        },
        "jz" => {
            if parts.len() != 2 { return Err(()); }
            Ok(Op::Jz(parts[1].to_string()))
        },
        "call" => {
            if parts.len() != 2 { return Err(()); }
            Ok(Op::Call(parts[1].to_string()))
        },
        "ret" => if parts.len() == 1 { Ok(Op::Ret) } else { Err(()) },
        "halt" => if parts.len() == 1 { Ok(Op::Halt) } else { Err(()) },
        _ => Err(()),
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let lines: Vec<&str> = input.lines().collect();

    // Pass 1: Identify labels and check for duplicates
    let mut label_map: HashMap<String, usize> = HashMap::new();
    let mut dup_error = false;
    let mut instr_count = 0;
    
    // We need to map each instruction line to its index in the instruction list
    // And record labels
    
    // First, determine which lines are instructions vs labels vs comments
    // A label definition line does not consume an instruction slot.
    // An instruction line consumes one slot.
    
    let mut parsed_ops: Vec<Option<Op>> = Vec::new(); // None for non-instruction lines
    let mut label_defs: Vec<(String, usize)> = Vec::new(); // name, line_index_in_original_lines? No, we just need names.
    
    // Actually, simpler:
    // Iterate lines.
    // If it's a label def, record it. Check duplicate.
    // If it's an instruction, parse it. If error, mark bad_instr_idx.
    // Store the instruction in a list.
    
    let mut instructions: Vec<Op> = Vec::new();
    let mut first_bad_instr_idx: Option<usize> = None;
    
    for line in &lines {
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        
        if trimmed.ends_with(':') {
            let name = &trimmed[..trimmed.len()-1];
            if !is_valid_label(name) {
                // Invalid label syntax. Is this "bad instruction"?
                // Spec says: "A line `name:` ... defines a label".
                // "Every other line is an instruction".
                // If it ends with colon but isn't valid label, it's ambiguous.
                // Usually treated as error. But which one?
                // Let's assume it's a bad instruction because it doesn't fit label rule strictly?
                // Or maybe ignore?
                // Given "ERR bad instruction" covers unknown opcode, wrong operand count...
                // I'll treat invalid label name as a bad instruction/error.
                // But wait, if I treat it as instruction, parse_instruction will fail on "name:"?
                // Yes.
                // However, we already detected it ends with :.
                // If name is invalid, we can't define a label.
                // It falls through to instruction parsing?
                // Let's say: if ends with :, try to parse as label. If valid, define. If invalid, treat as instruction (which will likely fail).
                
                // For now, let's just skip defining it and fall through to instruction parsing.
                // But `name:` is not a valid instruction format either usually.
                // Let's assume invalid label names result in ERR bad instruction when parsed as instruction.
                // So we don't define the label.
            } else {
                if label_map.contains_key(name) {
                    dup_error = true;
                } else {
                    label_map.insert(name.to_string(), instructions.len());
                }
                continue;
            }
        }
        
        // Try to parse as instruction
        match parse_instruction(trimmed) {
            Ok(op) => {
                instructions.push(op);
            }
            Err(_) => {
                if first_bad_instr_idx.is_none() {
                    first_bad_instr_idx = Some(instructions.len());
                }
                // Push a dummy op so indices align?
                // No, if it's bad, we stop validation.
                // But we need to know if there are subsequent labels pointing to it?
                // "scanning instructions in order" for bad instruction.
                // So we find the FIRST bad instruction.
                // We push it anyway to maintain indices for labels defined AFTER?
                // Labels point to "next instruction".
                // If a line is bad, is it considered an instruction?
                // "Every other line is an instruction".
                // So yes, it occupies a slot.
                // We need to store something.
                instructions.push(Op::Halt); // Dummy
            }
        }
    }
    
    // Validation Order:
    // 1. Duplicate Label
    if dup_error {
        println!("ERR duplicate label");
        return;
    }
    
    // 2. Bad Instruction
    if first_bad_instr_idx.is_some() {
        println!("ERR bad instruction");
        return;
    }
    
    // 3. Unknown Label
    // Scan instructions in order
    for op in &instructions {
        let label_name = match op {
            Op::Jmp(l) | Op::Jz(l) | Op::Call(l) => l,
            _ => continue,
        };
        if !label_map.contains_key(label_name) {
            println!("ERR unknown label");
            return;
        }
    }
    
    // Execution
    let mut stack: Vec<BigInt> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc = 0;
    let mut steps = 0;
    const MAX_STEPS: usize = 100000;
    const MAX_CALL_DEPTH: usize = 1000;
    
    let stdout = io::stdout();
    let mut handle = stdout.lock();

    while pc < instructions.len() {
        if steps >= MAX_STEPS {
            println!("ERR step limit");
            return;
        }
        steps += 1;
        
        let op = instructions[pc].clone();
        pc += 1; // Default advance
        
        match op {
            Op::Push(n) => {
                stack.push(n);
            }
            Op::Add => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.add(&b));
            }
            Op::Sub => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.sub(&b));
            }
            Op::Mul => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a.mul(&b));
            }
            Op::Div => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                match a.div_mod(&b) {
                    Ok((q, _)) => stack.push(q),
                    Err(_) => { println!("ERR division by zero"); return; }
                }
            }
            Op::Mod => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                match a.div_mod(&b) {
                    Ok((_, r)) => stack.push(r),
                    Err(_) => { println!("ERR division by zero"); return; }
                }
            }
            Op::Lt => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if a.cmp(&b) == std::cmp::Ordering::Less {
                    stack.push(BigInt::from_i64(1));
                } else {
                    stack.push(BigInt::from_i64(0));
                }
            }
            Op::Eq => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if a == b {
                    stack.push(BigInt::from_i64(1));
                } else {
                    stack.push(BigInt::from_i64(0));
                }
            }
            Op::Dup => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                let top = stack.last().unwrap().clone();
                stack.push(top);
            }
            Op::Swap => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(b);
                stack.push(a);
            }
            Op::Over => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let second = stack[stack.len()-2].clone();
                stack.push(second);
            }
            Op::Drop => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                stack.pop();
            }
            Op::Print => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                let val = stack.pop().unwrap();
                writeln!(handle, "{}", val.to_string()).unwrap();
            }
            Op::Jmp(l) => {
                pc = *label_map.get(&l).unwrap();
            }
            Op::Jz(l) => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                let val = stack.pop().unwrap();
                if val.is_zero() {
                    pc = *label_map.get(&l).unwrap();
                }
            }
            Op::Call(l) => {
                if call_stack.len() >= MAX_CALL_DEPTH {
                    println!("ERR call depth");
                    return;
                }
                call_stack.push(pc);
                pc = *label_map.get(&l).unwrap();
            }
            Op::Ret => {
                if call_stack.is_empty() {
                    println!("ERR return without call");
                    return;
                }
                pc = call_stack.pop().unwrap();
            }
            Op::Halt => {
                break;
            }
        }
    }
    
    handle.flush().unwrap();
}

impl BigInt {
    fn from_i64(n: i64) -> Self {
        if n == 0 { return Self::zero(); }
        let mut mag = Vec::new();
        let mut val = if n < 0 { -(n as i128) } else { n as i128 };
        while val > 0 {
            mag.push((val % BASE as i128) as u32);
            val /= BASE as i128;
        }
        BigInt { sign: if n < 0 { -1 } else { 1 }, mag }
    }
}
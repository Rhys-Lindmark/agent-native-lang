use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Debug, Clone)]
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

#[derive(Debug)]
enum Instr {
    Label(String),
    Op(Op),
}

fn is_name_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}
fn is_name_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}

fn valid_label(s: &str) -> bool {
    let mut cs = s.chars();
    match cs.next() {
        Some(c) if is_name_start(c) => {}
        _ => return false,
    }
    cs.all(is_name_char)
}

fn valid_int(s: &str) -> bool {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return false;
    }
    let mut i = 0;
    if bytes[0] == b'-' {
        i = 1;
        if i == bytes.len() {
            return false;
        }
    }
    for &b in &bytes[i..] {
        if !b.is_ascii_digit() {
            return false;
        }
    }
    true
}

fn parse_line(line: &str) -> Option<Instr> {
    // strip comment
    let line = match line.find('#') {
        Some(i) => &line[..i],
        None => line,
    };
    let line = line.trim();
    if line.is_empty() {
        return None;
    }
    if let Some(stripped) = line.strip_suffix(':') {
        // could be a label; must be a single token
        if valid_label(stripped) {
            return Some(Instr::Label(stripped.to_string()));
        }
        // otherwise treat as bad instruction
        return Some(Instr::Op(Op::Add)); // placeholder; will fix below
    }
    // Instruction: split on whitespace
    let parts: Vec<&str> = line.split_whitespace().collect();
    let op = match parts[0] {
        "push" => {
            if parts.len() != 2 || !valid_int(parts[1]) {
                return Some(Instr::Op(Op::Halt)); // placeholder bad
            }
            Op::Push(parts[1].to_string())
        }
        "add" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Add }
        "sub" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Sub }
        "mul" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Mul }
        "div" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Div }
        "mod" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Mod }
        "lt" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Lt }
        "eq" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Eq }
        "dup" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Dup }
        "swap" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Swap }
        "over" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Over }
        "drop" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Drop }
        "print" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Print }
        "jmp" => {
            if parts.len() != 2 || !valid_label(parts[1]) { return Some(Instr::Op(Op::Halt)); }
            Op::Jmp(parts[1].to_string())
        }
        "jz" => {
            if parts.len() != 2 || !valid_label(parts[1]) { return Some(Instr::Op(Op::Halt)); }
            Op::Jz(parts[1].to_string())
        }
        "call" => {
            if parts.len() != 2 || !valid_label(parts[1]) { return Some(Instr::Op(Op::Halt)); }
            Op::Call(parts[1].to_string())
        }
        "ret" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Ret }
        "halt" => { if parts.len() != 1 { return Some(Instr::Op(Op::Halt)); } Op::Halt }
        _ => return Some(Instr::Op(Op::Halt)), // placeholder bad
    };
    Some(Instr::Op(op))
}

// Sentinel marker for bad instruction during parse
const BAD_MARKER: &str = "\u{0}BAD";

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse lines
    let mut items: Vec<Instr> = Vec::new();
    let mut had_bad = false;

    for raw_line in input.lines() {
        // Detect bad instruction by re-parsing carefully
        let line = match raw_line.find('#') {
            Some(i) => &raw_line[..i],
            None => raw_line,
        };
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        if let Some(stripped) = line.strip_suffix(':') {
            if valid_label(stripped) {
                items.push(Instr::Label(stripped.to_string()));
                continue;
            } else {
                had_bad = true;
                items.push(Instr::Op(Op::Halt));
                continue;
            }
        }
        let parts: Vec<&str> = line.split_whitespace().collect();
        let op = match parts[0] {
            "push" => {
                if parts.len() != 2 || !valid_int(parts[1]) { had_bad = true; Op::Halt }
                else { Op::Push(parts[1].to_string()) }
            }
            "add" => { if parts.len() != 1 { had_bad = true; } Op::Add }
            "sub" => { if parts.len() != 1 { had_bad = true; } Op::Sub }
            "mul" => { if parts.len() != 1 { had_bad = true; } Op::Mul }
            "div" => { if parts.len() != 1 { had_bad = true; } Op::Div }
            "mod" => { if parts.len() != 1 { had_bad = true; } Op::Mod }
            "lt" => { if parts.len() != 1 { had_bad = true; } Op::Lt }
            "eq" => { if parts.len() != 1 { had_bad = true; } Op::Eq }
            "dup" => { if parts.len() != 1 { had_bad = true; } Op::Dup }
            "swap" => { if parts.len() != 1 { had_bad = true; } Op::Swap }
            "over" => { if parts.len() != 1 { had_bad = true; } Op::Over }
            "drop" => { if parts.len() != 1 { had_bad = true; } Op::Drop }
            "print" => { if parts.len() != 1 { had_bad = true; } Op::Print }
            "jmp" => {
                if parts.len() != 2 || !valid_label(parts[1]) { had_bad = true; Op::Halt }
                else { Op::Jmp(parts[1].to_string()) }
            }
            "jz" => {
                if parts.len() != 2 || !valid_label(parts[1]) { had_bad = true; Op::Halt }
                else { Op::Jz(parts[1].to_string()) }
            }
            "call" => {
                if parts.len() != 2 || !valid_label(parts[1]) { had_bad = true; Op::Halt }
                else { Op::Call(parts[1].to_string()) }
            }
            "ret" => { if parts.len() != 1 { had_bad = true; } Op::Ret }
            "halt" => { if parts.len() != 1 { had_bad = true; } Op::Halt }
            _ => { had_bad = true; Op::Halt }
        };
        items.push(Instr::Op(op));
    }

    // First: duplicate labels
    let mut labels: HashMap<String, usize> = HashMap::new();
    let mut dup = false;
    for item in &items {
        if let Instr::Label(name) = item {
            if labels.contains_key(name) {
                dup = true;
                break;
            }
            labels.insert(name.clone(), 0);
        }
    }
    if dup {
        println!("ERR duplicate label");
        return;
    }

    // Build instruction list (non-label) with label -> instruction index
    let mut instrs: Vec<Op> = Vec::new();
    let mut label_map: HashMap<String, usize> = HashMap::new();
    for item in &items {
        match item {
            Instr::Label(name) => {
                label_map.insert(name.clone(), instrs.len());
            }
            Instr::Op(op) => {
                instrs.push(op.clone());
            }
        }
    }

    // Check bad instruction
    if had_bad {
        println!("ERR bad instruction");
        return;
    }

    // Check unknown labels
    for op in &instrs {
        match op {
            Op::Jmp(l) | Op::Jz(l) | Op::Call(l) => {
                if !label_map.contains_key(l) {
                    println!("ERR unknown label");
                    return;
                }
            }
            _ => {}
        }
    }

    // Execute
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc: usize = 0;
    let mut steps: usize = 0;
    let mut out = String::new();

    loop {
        if pc >= instrs.len() {
            break;
        }
        steps += 1;
        if steps > 100000 {
            out.push_str("ERR step limit\n");
            break;
        }
        match &instrs[pc] {
            Op::Push(s) => {
                let v: i128 = s.parse().unwrap();
                stack.push(v);
                pc += 1;
            }
            Op::Add | Op::Sub | Op::Mul | Op::Div | Op::Mod | Op::Lt | Op::Eq => {
                if stack.len() < 2 {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                let r = match &instrs[pc] {
                    Op::Add => a + b,
                    Op::Sub => a - b,
                    Op::Mul => a * b,
                    Op::Div => {
                        if b == 0 {
                            out.push_str("ERR division by zero\n");
                            break;
                        }
                        a / b
                    }
                    Op::Mod => {
                        if b == 0 {
                            out.push_str("ERR division by zero\n");
                            break;
                        }
                        a % b
                    }
                    Op::Lt => if a < b { 1 } else { 0 },
                    Op::Eq => if a == b { 1 } else { 0 },
                    _ => unreachable!(),
                };
                stack.push(r);
                pc += 1;
            }
            Op::Dup => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let v = *stack.last().unwrap();
                stack.push(v);
                pc += 1;
            }
            Op::Swap => {
                if stack.len() < 2 {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let n = stack.len();
                stack.swap(n - 1, n - 2);
                pc += 1;
            }
            Op::Over => {
                if stack.len() < 2 {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack[stack.len() - 2];
                stack.push(v);
                pc += 1;
            }
            Op::Drop => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                stack.pop();
                pc += 1;
            }
            Op::Print => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack.pop().unwrap();
                out.push_str(&v.to_string());
                out.push('\n');
                pc += 1;
            }
            Op::Jmp(l) => {
                pc = label_map[l];
            }
            Op::Jz(l) => {
                if stack.is_empty() {
                    out.push_str("ERR stack underflow\n");
                    break;
                }
                let v = stack.pop().unwrap();
                if v == 0 {
                    pc = label_map[l];
                } else {
                    pc += 1;
                }
            }
            Op::Call(l) => {
                if call_stack.len() >= 1000 {
                    out.push_str("ERR call depth\n");
                    break;
                }
                call_stack.push(pc + 1);
                pc = label_map[l];
            }
            Op::Ret => {
                if call_stack.is_empty() {
                    out.push_str("ERR return without call\n");
                    break;
                }
                pc = call_stack.pop().unwrap();
            }
            Op::Halt => {
                break;
            }
        }
    }

    print!("{}", out);
    io::stdout().flush().unwrap();
}

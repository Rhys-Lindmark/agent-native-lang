use std::collections::HashMap;
use std::io::{self, BufRead};

#[derive(Debug, Clone)]
enum Instr {
    Push(i128),
    Add, Sub, Mul, Div, Mod,
    Lt, Eq,
    Dup, Swap, Over, Drop,
    Print,
    Jmp(usize),
    Jz(usize),
    Call(usize),
    Ret,
    Halt,
}

fn main() {
    let stdin = io::stdin();
    let lines = stdin.lock().lines();

    let mut labels_map: HashMap<String, usize> = HashMap::new();
    let mut raw_instrs = Vec::new();
    let mut program = Vec::new();

    // Phase 1: Lexing and Label Collection
    for line in lines {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        let line = line.split('#').next().unwrap_or("").trim();
        if line.is_empty() {
            continue;
        }

        if line.ends_with(':') {
            let label = &line[..line.len() - 1];
            if label.is_empty() || !is_valid_label(label) {
                // The prompt says labels are letter/underscore then letters, digits, underscores.
                // If it's just a colon or invalid, we treat it as a bad instruction if not a label.
                // However, the spec says "name: ... defines a label".
            }
            if labels_map.contains_key(label) {
                println!("ERR duplicate label");
                return;
            }
            labels_map.insert(label.to_string(), program.len() + raw_instrs.len());
            // Labels don't count as instructions in the final program vector
        } else {
            raw_instrs.push(line.to_string());
        }
    }

    // We need to resolve labels. Since labels can point forward, we do it in two passes.
    // First, we map the raw instructions to indices.
    let mut parsed_instrs = Vec::new();
    let mut label_references = Vec::new(); // (instr_idx, label_name)

    for line in raw_instrs {
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() { continue; }
        match parts[0] {
            "push" => {
                if parts.len() != 2 { println!("ERR bad instruction"); return; }
                if let Ok(n) = parts[1].parse::<i128>() {
                    parsed_instrs.push(Instr::Push(n));
                } else {
                    println!("ERR bad instruction");
                    return;
                }
            }
            "add" if parts.len() == 1 => parsed_instrs.push(Instr::Add),
            "sub" if parts.len() == 1 => parsed_instrs.push(Instr::Sub),
            "mul" if parts.len() == 1 => parsed_instrs.push(Instr::Mul),
            "div" if parts.len() == 1 => parsed_instrs.push(Instr::Div),
            "mod" if parts.len() == 1 => parsed_instrs.push(Instr::Mod),
            "lt" if parts.len() == 1 => parsed_instrs.push(Instr::Lt),
            "eq" if parts.len() == 1 => parsed_instrs.push(Instr::Eq),
            "dup" if parts.len() == 1 => parsed_instrs.push(Instr::Dup),
            "swap" if parts.len() == 1 => parsed_instrs.push(Instr::Swap),
            "over" if parts.len() == 1 => parsed_instrs.push(Instr::Over),
            "drop" if parts.len() == 1 => parsed_instrs.push(Instr::Drop),
            "print" if parts.len() == 1 => parsed_instrs.push(Instr::Print),
            "ret" if parts.len() == 1 => parsed_instrs.push(Instr::Ret),
            "halt" if parts.len() == 1 => parsed_instrs.push(Instr::Halt),
            "jmp" if parts.len() == 2 => {
                label_references.push((parsed_instrs.len(), parts[1].to_string()));
                parsed_instrs.push(Instr::Jmp(0));
            }
            "jz" if parts.len() == 2 => {
                label_references.push((parsed_instrs.len(), parts[1].to_string()));
                parsed_instrs.push(Instr::Jz(0));
            }
            "call" if parts.len() == 2 => {
                label_references.push((parsed_instrs.len(), parts[1].to_string()));
                parsed_instrs.push(Instr::Call(0));
            }
            _ => {
                println!("ERR bad instruction");
                return;
            }
        }
    }

    // Resolve labels
    for (idx, name) in label_references {
        let target = match labels_map.get(&name) {
            Some(&t) => t,
            None => { println!("ERR unknown label"); return; }
        };
        match &mut parsed_instrs[idx] {
            Instr::Jmp(ref mut t) => *t = target,
            Instr::Jz(ref mut t) => *t = target,
            Instr::Call(ref mut t) => *t = target,
            _ => unreachable!(),
        }
    }

    program = parsed_instrs;

    // Runtime
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new();
    let mut pc = 0;
    let mut steps = 0;

    while pc < program.len() {
        if steps >= 100001 {
            println!("ERR step limit");
            return;
        }
        steps += 1;

        let instr = program[pc].clone();
        match instr {
            Instr::Push(n) => {
                stack.push(n);
                pc += 1;
            }
            Instr::Add => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a + b);
                pc += 1;
            }
            Instr::Sub => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a - b);
                pc += 1;
            }
            Instr::Mul => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a * b);
                pc += 1;
            }
            Instr::Div => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 { println!("ERR division by zero"); return; }
                stack.push(a / b);
                pc += 1;
            }
            Instr::Mod => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 { println!("ERR division by zero"); return; }
                stack.push(a % b);
                pc += 1;
            }
            Instr::Lt => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a < b { 1 } else { 0 });
                pc += 1;
            }
            Instr::Eq => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a == b { 1 } else { 0 });
                pc += 1;
            }
            Instr::Dup => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                let a = *stack.last().unwrap();
                stack.push(a);
                pc += 1;
            }
            Instr::Swap => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(b);
                stack.push(a);
                pc += 1;
            }
            Instr::Over => {
                if stack.len() < 2 { println!("ERR stack underflow"); return; }
                let a = stack[stack.len() - 2];
                stack.push(a);
                pc += 1;
            }
            Instr::Drop => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                stack.pop();
                pc += 1;
            }
            Instr::Print => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                println!("{}", stack.pop().unwrap());
                pc += 1;
            }
            Instr::Jmp(t) => pc = t,
            Instr::Jz(t) => {
                if stack.is_empty() { println!("ERR stack underflow"); return; }
                let v = stack.pop().unwrap();
                if v == 0 { pc = t; } else { pc += 1; }
            }
            Instr::Call(t) => {
                if call_stack.len() >= 1000 { println!("ERR call depth"); return; }
                call_stack.push(pc + 1);
                pc = t;
            }
            Instr::Ret => {
                if let Some(ret_pc) = call_stack.pop() {
                    pc = ret_pc;
                } else {
                    println!("ERR return without call");
                    return;
                }
            }
            Instr::Halt => break,
        }
    }
}

fn is_valid_label(s: &str) -> bool {
    let mut chars = s.chars();
    if let Some(first) = chars.next() {
        if first.is_ascii_alphabetic() || first == '_' {
            return chars.all(|c| c.is_ascii_alphanumeric() || c == '_');
        }
    }
    false
}

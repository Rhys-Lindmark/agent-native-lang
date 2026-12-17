use std::collections::HashMap;
use std::io::{self, Read, Write};

#[derive(Debug, Clone)]
enum Instruction {
    Push(i64),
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

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let lines: Vec<&str> = input.lines().collect();
    let mut program = Vec::new();
    let mut labels = HashMap::new();
    let mut current_label = None;

    // First pass: collect labels and validate program structure
    for line in lines {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }

        if let Some(label) = line.strip_suffix(':') {
            if label.is_empty() {
                println!("ERR bad instruction");
                return;
            }
            if labels.insert(label, program.len()).is_some() {
                println!("ERR duplicate label");
                return;
            }
            current_label = Some(label.to_string());
            continue;
        }

        if let Some(label) = current_label.take() {
            program.push((label, line.to_string()));
        } else {
            program.push((String::new(), line.to_string()));
        }
    }

    // Second pass: parse instructions and validate
    let mut instructions = Vec::new();
    for (label, line) in program {
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            println!("ERR bad instruction");
            return;
        }

        let instr = match parts[0] {
            "push" => {
                if parts.len() != 2 {
                    println!("ERR bad instruction");
                    return;
                }
                match parts[1].parse::<i64>() {
                    Ok(n) => Instruction::Push(n),
                    Err(_) => {
                        println!("ERR bad instruction");
                        return;
                    }
                }
            }
            "add" => Instruction::Add,
            "sub" => Instruction::Sub,
            "mul" => Instruction::Mul,
            "div" => Instruction::Div,
            "mod" => Instruction::Mod,
            "lt" => Instruction::Lt,
            "eq" => Instruction::Eq,
            "dup" => Instruction::Dup,
            "swap" => Instruction::Swap,
            "over" => Instruction::Over,
            "drop" => Instruction::Drop,
            "print" => Instruction::Print,
            "jmp" => {
                if parts.len() != 2 {
                    println!("ERR bad instruction");
                    return;
                }
                if !labels.contains_key(parts[1]) {
                    println!("ERR unknown label");
                    return;
                }
                Instruction::Jmp(parts[1].to_string())
            }
            "jz" => {
                if parts.len() != 2 {
                    println!("ERR bad instruction");
                    return;
                }
                if !labels.contains_key(parts[1]) {
                    println!("ERR unknown label");
                    return;
                }
                Instruction::Jz(parts[1].to_string())
            }
            "call" => {
                if parts.len() != 2 {
                    println!("ERR bad instruction");
                    return;
                }
                if !labels.contains_key(parts[1]) {
                    println!("ERR unknown label");
                    return;
                }
                Instruction::Call(parts[1].to_string())
            }
            "ret" => Instruction::Ret,
            "halt" => Instruction::Halt,
            _ => {
                println!("ERR bad instruction");
                return;
            }
        };
        instructions.push((label, instr));
    }

    // Execution
    let mut stack = Vec::new();
    let mut call_stack = Vec::new();
    let mut pc = 0;
    let mut step_count = 0;
    let mut output = String::new();

    while let Some((_, instr)) = instructions.get(pc) {
        step_count += 1;
        if step_count > 100000 {
            println!("{}", output);
            println!("ERR step limit");
            return;
        }

        match instr {
            Instruction::Push(n) => {
                stack.push(*n);
                pc += 1;
            }
            Instruction::Add => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a + b);
                pc += 1;
            }
            Instruction::Sub => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a - b);
                pc += 1;
            }
            Instruction::Mul => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a * b);
                pc += 1;
            }
            Instruction::Div => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    println!("{}", output);
                    println!("ERR division by zero");
                    return;
                }
                stack.push(a / b);
                pc += 1;
            }
            Instruction::Mod => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    println!("{}", output);
                    println!("ERR division by zero");
                    return;
                }
                stack.push(a % b);
                pc += 1;
            }
            Instruction::Lt => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a < b { 1 } else { 0 });
                pc += 1;
            }
            Instruction::Eq => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a == b { 1 } else { 0 });
                pc += 1;
            }
            Instruction::Dup => {
                if stack.is_empty() {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let a = stack.last().unwrap();
                stack.push(*a);
                pc += 1;
            }
            Instruction::Swap => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let a = stack.pop().unwrap();
                let b = stack.pop().unwrap();
                stack.push(a);
                stack.push(b);
                pc += 1;
            }
            Instruction::Over => {
                if stack.len() < 2 {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let a = stack[stack.len() - 2];
                stack.push(a);
                pc += 1;
            }
            Instruction::Drop => {
                if stack.is_empty() {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                stack.pop().unwrap();
                pc += 1;
            }
            Instruction::Print => {
                if stack.is_empty() {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let val = stack.pop().unwrap();
                output.push_str(&format!("{}\n", val));
                pc += 1;
            }
            Instruction::Jmp(label) => {
                let target = labels[label];
                pc = target;
            }
            Instruction::Jz(label) => {
                if stack.is_empty() {
                    println!("{}", output);
                    println!("ERR stack underflow");
                    return;
                }
                let val = stack.pop().unwrap();
                if val == 0 {
                    let target = labels[label];
                    pc = target;
                } else {
                    pc += 1;
                }
            }
            Instruction::Call(label) => {
                if call_stack.len() >= 1000 {
                    println!("{}", output);
                    println!("ERR call depth");
                    return;
                }
                let target = labels[label];
                call_stack.push(pc + 1);
                pc = target;
            }
            Instruction::Ret => {
                if call_stack.is_empty() {
                    println!("{}", output);
                    println!("ERR return without call");
                    return;
                }
                pc = call_stack.pop().unwrap();
            }
            Instruction::Halt => {
                break;
            }
        }
    }

    print!("{}", output);
}

use std::collections::HashMap;
use std::io::{self, BufRead};

#[derive(Debug, Clone)]
enum Instruction {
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
enum ParseError {
    DuplicateLabel(String),
    BadInstruction(String),
    UnknownLabel(String),
}

fn parse_program(input: &str) -> Result<(Vec<Instruction>, HashMap<String, usize>), ParseError> {
    let mut instructions = Vec::new();
    let mut labels = HashMap::new();
    let mut label_defs = HashMap::new();

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }

        // Check for label definition
        if let Some(name) = line.strip_suffix(':') {
            if !name.chars().next().unwrap().is_ascii_alphabetic() && name.chars().next().unwrap() != '_' {
                return Err(ParseError::BadInstruction(format!("Invalid label: {}", name)));
            }
            if label_defs.contains_key(name) {
                return Err(ParseError::DuplicateLabel(name.to_string()));
            }
            label_defs.insert(name.to_string(), instructions.len());
            continue;
        }

        // Parse instruction
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "push" => {
                if parts.len() != 2 {
                    return Err(ParseError::BadInstruction("push requires exactly one operand".to_string()));
                }
                instructions.push(Instruction::Push(parts[1].to_string()));
            }
            "add" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("add takes no operands".to_string()));
                }
                instructions.push(Instruction::Add);
            }
            "sub" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("sub takes no operands".to_string()));
                }
                instructions.push(Instruction::Sub);
            }
            "mul" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("mul takes no operands".to_string()));
                }
                instructions.push(Instruction::Mul);
            }
            "div" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("div takes no operands".to_string()));
                }
                instructions.push(Instruction::Div);
            }
            "mod" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("mod takes no operands".to_string()));
                }
                instructions.push(Instruction::Mod);
            }
            "lt" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("lt takes no operands".to_string()));
                }
                instructions.push(Instruction::Lt);
            }
            "eq" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("eq takes no operands".to_string()));
                }
                instructions.push(Instruction::Eq);
            }
            "dup" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("dup takes no operands".to_string()));
                }
                instructions.push(Instruction::Dup);
            }
            "swap" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("swap takes no operands".to_string()));
                }
                instructions.push(Instruction::Swap);
            }
            "over" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("over takes no operands".to_string()));
                }
                instructions.push(Instruction::Over);
            }
            "drop" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("drop takes no operands".to_string()));
                }
                instructions.push(Instruction::Drop);
            }
            "print" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("print takes no operands".to_string()));
                }
                instructions.push(Instruction::Print);
            }
            "jmp" => {
                if parts.len() != 2 {
                    return Err(ParseError::BadInstruction("jmp requires exactly one operand".to_string()));
                }
                instructions.push(Instruction::Jmp(parts[1].to_string()));
            }
            "jz" => {
                if parts.len() != 2 {
                    return Err(ParseError::BadInstruction("jz requires exactly one operand".to_string()));
                }
                instructions.push(Instruction::Jz(parts[1].to_string()));
            }
            "call" => {
                if parts.len() != 2 {
                    return Err(ParseError::BadInstruction("call requires exactly one operand".to_string()));
                }
                instructions.push(Instruction::Call(parts[1].to_string()));
            }
            "ret" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("ret takes no operands".to_string()));
                }
                instructions.push(Instruction::Ret);
            }
            "halt" => {
                if parts.len() != 1 {
                    return Err(ParseError::BadInstruction("halt takes no operands".to_string()));
                }
                instructions.push(Instruction::Halt);
            }
            _ => {
                return Err(ParseError::BadInstruction(format!("Unknown opcode: {}", parts[0])));
            }
        }
    }

    // Verify all labels exist
    for instr in &instructions {
        match instr {
            Instruction::Jmp(label) | Instruction::Jz(label) | Instruction::Call(label) => {
                if !label_defs.contains_key(label) {
                    return Err(ParseError::UnknownLabel(label.clone()));
                }
            }
            _ => {}
        }
    }

    // Build final label mapping
    for (name, pos) in label_defs {
        labels.insert(name, pos);
    }

    Ok((instructions, labels))
}

fn run_program(instructions: &[Instruction], labels: &HashMap<String, usize>) -> Result<(), String> {
    let mut stack = Vec::new();
    let mut call_stack = Vec::new();
    let mut pc = 0;
    let mut step_count = 0;
    let max_steps = 100_000;
    let max_call_depth = 1000;

    while pc < instructions.len() {
        if step_count >= max_steps {
            return Err("ERR step limit".to_string());
        }
        step_count += 1;

        match &instructions[pc] {
            Instruction::Push(val_str) => {
                match val_str.parse::<i128>() {
                    Ok(val) => stack.push(val),
                    Err(_) => return Err("ERR bad instruction".to_string()),
                }
            }
            Instruction::Add => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a + b);
            }
            Instruction::Sub => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a - b);
            }
            Instruction::Mul => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a * b);
            }
            Instruction::Div => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    return Err("ERR division by zero".to_string());
                }
                stack.push(a / b);
            }
            Instruction::Mod => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    return Err("ERR division by zero".to_string());
                }
                stack.push(a % b);
            }
            Instruction::Lt => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a < b { 1 } else { 0 });
            }
            Instruction::Eq => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a == b { 1 } else { 0 });
            }
            Instruction::Dup => {
                if stack.is_empty() {
                    return Err("ERR stack underflow".to_string());
                }
                let a = stack.last().unwrap().clone();
                stack.push(a);
            }
            Instruction::Swap => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let a = stack.pop().unwrap();
                let b = stack.pop().unwrap();
                stack.push(a);
                stack.push(b);
            }
            Instruction::Over => {
                if stack.len() < 2 {
                    return Err("ERR stack underflow".to_string());
                }
                let a = stack[stack.len() - 2].clone();
                stack.push(a);
            }
            Instruction::Drop => {
                if stack.is_empty() {
                    return Err("ERR stack underflow".to_string());
                }
                stack.pop().unwrap();
            }
            Instruction::Print => {
                if stack.is_empty() {
                    return Err("ERR stack underflow".to_string());
                }
                let val = stack.pop().unwrap();
                println!("{}", val);
            }
            Instruction::Jmp(label) => {
                if let Some(&new_pc) = labels.get(label) {
                    pc = new_pc;
                    continue;
                }
            }
            Instruction::Jz(label) => {
                if stack.is_empty() {
                    return Err("ERR stack underflow".to_string());
                }
                let val = stack.pop().unwrap();
                if val == 0 {
                    if let Some(&new_pc) = labels.get(label) {
                        pc = new_pc;
                        continue;
                    }
                }
            }
            Instruction::Call(label) => {
                if call_stack.len() >= max_call_depth {
                    return Err("ERR call depth".to_string());
                }
                if let Some(&new_pc) = labels.get(label) {
                    call_stack.push(pc + 1);
                    pc = new_pc;
                    continue;
                }
            }
            Instruction::Ret => {
                if call_stack.is_empty() {
                    return Err("ERR return without call".to_string());
                }
                pc = call_stack.pop().unwrap();
                continue;
            }
            Instruction::Halt => {
                return Ok(());
            }
        }
        pc += 1;
    }

    Ok(())
}

fn main() {
    let stdin = io::stdin();
    let input = stdin.lock().lines().map(|l| l.unwrap()).collect::<Vec<_>>().join("\n");

    match parse_program(&input) {
        Ok((instructions, labels)) => {
            if let Err(e) = run_program(&instructions, &labels) {
                println!("{}", e);
            }
        }
        Err(e) => {
            match e {
                ParseError::DuplicateLabel(name) => println!("ERR duplicate label"),
                ParseError::BadInstruction(msg) => println!("ERR bad instruction"),
                ParseError::UnknownLabel(name) => println!("ERR unknown label"),
            }
        }
    }
}

use std::io::{self, Read, Write};
use std::collections::HashMap;

#[derive(Clone)]
struct Instr {
    opcode: String,
    operands: Vec<String>,
}

fn parse_int(s: &str) -> Option<i128> {
    s.parse::<i128>().ok()
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let lines: Vec<&str> = input.lines().collect();

    // First pass: lex and collect labels/instructions
    let mut label_positions: HashMap<String, usize> = HashMap::new();
    let mut instructions: Vec<Instr> = Vec::new();
    let mut all_labels: Vec<(String, usize)> = Vec::new(); // (label_name, instruction_index)

    for line in lines {
        // Strip comment
        let code_part = if let Some(pos) = line.find('#') {
            &line[..pos]
        } else {
            line
        };

        // Trim whitespace
        let trimmed = code_part.trim();

        // Skip empty lines
        if trimmed.is_empty() {
            continue;
        }

        // Check if it's a label definition
        if trimmed.ends_with(':') {
            let name = &trimmed[..trimmed.len()-1];
            // Validate label name: letter or underscore, then letters/digits/underscores
            if name.is_empty() {
                // Invalid label name, but we'll treat as bad instruction later? 
                // Actually per spec, "name:" defines a label. If the name is invalid, 
                // it might be treated as an instruction. Let's check carefully.
                // The spec says: A line `name:` (name = letter or underscore, then letters, digits, underscores) defines a label.
                // So if it ends with ':' but the name isn't valid, it's not a label definition.
                // It would fall through to being parsed as an instruction.
                // But wait, what if someone writes "123:" ? That's not a valid label name.
                // So it should be treated as an instruction.
                
                // Let's re-evaluate: we only treat as label if the name matches the pattern.
                if !is_valid_label_name(name) {
                    // Not a label, treat as instruction
                    let instr = parse_instruction(trimmed);
                    match instr {
                        Ok(i) => instructions.push(i),
                        Err(_) => {
                            println!("ERR bad instruction");
                            return;
                        }
                    }
                    continue;
                }
            } else if !is_valid_label_name(name) {
                // Not a valid label name, treat as instruction
                let instr = parse_instruction(trimmed);
                match instr {
                    Ok(i) => instructions.push(i),
                    Err(_) => {
                        println!("ERR bad instruction");
                        return;
                    }
                }
                continue;
            }

            // Valid label
            if label_positions.contains_key(name) {
                println!("ERR duplicate label");
                return;
            }
            label_positions.insert(name.to_string(), instructions.len());
            all_labels.push((name.to_string(), instructions.len()));
        } else {
            // Instruction
            let instr = parse_instruction(trimmed);
            match instr {
                Ok(i) => instructions.push(i),
                Err(_) => {
                    println!("ERR bad instruction");
                    return;
                }
            }
        }
    }

    // Second pass: validate labels referenced by jmp/jz/call
    for instr in &instructions {
        match instr.opcode.as_str() {
            "jmp" | "jz" | "call" => {
                if instr.operands.len() != 1 {
                    println!("ERR bad instruction");
                    return;
                }
                let label = &instr.operands[0];
                if !label_positions.contains_key(label) {
                    println!("ERR unknown label");
                    return;
                }
            }
            _ => {}
        }
    }

    // Execute
    let mut stack: Vec<i128> = Vec::new();
    let mut call_stack: Vec<usize> = Vec::new(); // stores next instruction index to return to
    let mut pc: usize = 0;
    let mut steps: u64 = 0;
    const MAX_STEPS: u64 = 100000;
    const MAX_CALL_DEPTH: usize = 1000;

    while pc < instructions.len() {
        steps += 1;
        if steps > MAX_STEPS {
            println!("ERR step limit");
            return;
        }

        let instr = &instructions[pc];
        let op = instr.opcode.as_str();
        let ops = &instr.operands;

        match op {
            "push" => {
                if ops.len() != 1 {
                    // Should have been caught in validation, but just in case
                    println!("ERR bad instruction");
                    return;
                }
                let val = parse_int(&ops[0]).unwrap(); // Already validated
                stack.push(val);
                pc += 1;
            }
            "add" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a + b);
                pc += 1;
            }
            "sub" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a - b);
                pc += 1;
            }
            "mul" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(a * b);
                pc += 1;
            }
            "div" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    println!("ERR division by zero");
                    return;
                }
                // Truncated toward zero
                let q = a / b; // Rust integer division truncates toward zero
                stack.push(q);
                pc += 1;
            }
            "mod" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                if b == 0 {
                    println!("ERR division by zero");
                    return;
                }
                // Remainder with sign of a
                let r = a % b; // In Rust, % has the same sign as the dividend (a)
                stack.push(r);
                pc += 1;
            }
            "lt" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a < b { 1 } else { 0 });
                pc += 1;
            }
            "eq" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let b = stack.pop().unwrap();
                let a = stack.pop().unwrap();
                stack.push(if a == b { 1 } else { 0 });
                pc += 1;
            }
            "dup" => {
                if stack.len() < 1 {
                    println!("ERR stack underflow");
                    return;
                }
                let top = *stack.last().unwrap();
                stack.push(top);
                pc += 1;
            }
            "swap" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let len = stack.len();
                stack.swap(len - 1, len - 2);
                pc += 1;
            }
            "over" => {
                if stack.len() < 2 {
                    println!("ERR stack underflow");
                    return;
                }
                let second = stack[stack.len() - 2];
                stack.push(second);
                pc += 1;
            }
            "drop" => {
                if stack.len() < 1 {
                    println!("ERR stack underflow");
                    return;
                }
                stack.pop();
                pc += 1;
            }
            "print" => {
                if stack.len() < 1 {
                    println!("ERR stack underflow");
                    return;
                }
                let val = stack.pop().unwrap();
                println!("{}", val);
                pc += 1;
            }
            "jmp" => {
                let label = &ops[0];
                pc = label_positions[label];
            }
            "jz" => {
                if stack.len() < 1 {
                    println!("ERR stack underflow");
                    return;
                }
                let val = stack.pop().unwrap();
                if val == 0 {
                    let label = &ops[0];
                    pc = label_positions[label];
                } else {
                    pc += 1;
                }
            }
            "call" => {
                if call_stack.len() >= MAX_CALL_DEPTH {
                    println!("ERR call depth");
                    return;
                }
                let label = &ops[0];
                call_stack.push(pc + 1);
                pc = label_positions[label];
            }
            "ret" => {
                if call_stack.is_empty() {
                    println!("ERR return without call");
                    return;
                }
                pc = call_stack.pop().unwrap();
            }
            "halt" => {
                return;
            }
            _ => {
                println!("ERR bad instruction");
                return;
            }
        }
    }
}

fn is_valid_label_name(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    let first = s.chars().next().unwrap();
    if !(first.is_ascii_alphabetic() || first == '_') {
        return false;
    }
    for c in s.chars() {
        if !(c.is_ascii_alphanumeric() || c == '_') {
            return false;
        }
    }
    true
}

fn parse_instruction(line: &str) -> Result<Instr, ()> {
    let parts: Vec<&str> = line.split_whitespace().collect();
    if parts.is_empty() {
        return Err(());
    }
    let opcode = parts[0].to_string();
    let operands: Vec<String> = parts[1..].iter().map(|s| s.to_string()).collect();

    // Validate operand count based on opcode
    let valid = match opcode.as_str() {
        "push" => operands.len() == 1 && parse_int(&operands[0]).is_some(),
        "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" => operands.len() == 0,
        "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" => operands.len() == 0,
        "jmp" | "jz" | "call" => operands.len() == 1,
        _ => false,
    };

    if !valid {
        return Err(());
    }

    Ok(Instr { opcode, operands })
}
